import hmac
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from .config import settings
from .db import session
from .models import User, Entitlement
from .services.audit import sign

bearer = HTTPBearer(auto_error=False)

def token(user):
    return jwt.encode({'sub': user.id, 'exp': datetime.now(timezone.utc)+timedelta(hours=8), 'aud': 'coastal-local', 'iss': 'coastal-local-persona-simulator'}, settings().jwt_secret_key, algorithm='HS256')

async def current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer), db=Depends(session)):
    if not credentials: raise HTTPException(401, 'Select a local persona to begin')
    try:
        payload = jwt.decode(credentials.credentials, settings().jwt_secret_key, algorithms=['HS256'], audience='coastal-local', issuer='coastal-local-persona-simulator')
        user = await db.get(User, payload['sub'])
        if not user: raise ValueError()
    except Exception: raise HTTPException(401, 'Session expired or invalid') from None
    today = datetime.now(ZoneInfo('Asia/Kolkata')).date().isoformat()
    manifest = (await db.scalars(select(Entitlement).where(Entitlement.user_id == user.id, Entitlement.centre_id == user.centre_id, Entitlement.manifest_date == today))).first()
    if not manifest or not hmac.compare_digest(manifest.signature, sign({'user_id': user.id, 'centre_id': user.centre_id, 'manifest_date': today})):
        raise HTTPException(403, 'Nightly centre entitlement manifest missing or invalid; access denied')
    return user

def require_role(user, *roles):
    if user.role not in roles: raise HTTPException(403, 'This action requires an authorized persona')

async def get_lc(db, id, user, lock=False):
    from .models import Presentation
    query = select(Presentation).where(Presentation.id == id, Presentation.centre_id == user.centre_id)
    if lock: query = query.with_for_update()
    lc = (await db.scalars(query)).first()
    if not lc: raise HTTPException(404, 'Presentation not found in your centre')
    if lock and lc.channel == 'EXECUTIVE_DEMO': raise HTTPException(403, 'Executive demo executions cannot be reviewed or assigned as customer cases')
    return lc
