"""Fictional corporate details for synthetic PDFs; not registered-entity verification."""
def exporter_metadata(name):
    name=name.casefold()
    if any(x in name for x in ('pune','deccan','sahyadri')):
        state,city,cin,address,tel='27','Pune','U29100PN2011PTC139842','Plot B-14, MIDC Chakan Industrial Area Phase II, Pune, Maharashtra 410501, India','+91-20-6712-8800'
    elif any(x in name for x in ('southern spices','malabar','kochi','oceanstar')):
        state,city,cin,address,tel='32','Kochi','U15490KL2011PTC028442','Plot 12, KINFRA Industrial Park, Kochi, Kerala 683562, India','+91-484-240-8800'
    elif any(x in name for x in ('lotus','karnataka','bengaluru')):
        state,city,cin,address,tel='29','Bengaluru','U29100KA2011PTC059842','Plot 21, Peenya Industrial Estate, Bengaluru, Karnataka 560058, India','+91-80-2839-8800'
    elif 'mumbai' in name:
        state,city,cin,address,tel='27','Mumbai','U29100MH2011PTC219842','Plot 14, MIDC Andheri East, Mumbai, Maharashtra 400093, India','+91-22-6712-8800'
    elif any(x in name for x in ('coromandel','chennai','kaveri')):
        state,city,cin,address,tel='33','Chennai','U17119TN2008PTC012345','Plot 8, Ambattur Industrial Estate, Chennai, Tamil Nadu 600058, India','+91-44-2625-8800'
    else:
        state,city,cin,address,tel='33','Tiruppur','U17119TZ2008PTC012345','SIDCO Industrial Estate, Tiruppur, Tamil Nadu 641606, India','+91-421-220-4455'
    return {'gstin':state+'AAACP4120M1Z8','pan':'AAACP4120M','cin':cin,'factory_address':address,'factory_address_short':city+', India','tel':tel}
