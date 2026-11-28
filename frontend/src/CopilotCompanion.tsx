import { useId } from "react";

/** A code-native mascot: transform/opacity animations, no images or runtime loop. */
export function CopilotCompanion({
  size = 36,
  thinking = false,
}: {
  size?: number;
  thinking?: boolean;
}) {
  const gradient = "copilot-spark-" + useId().replace(/:/g, "");
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 64 64"
      fill="none"
      aria-hidden="true"
      className={"copilot-companion" + (thinking ? " is-thinking" : "")}
    >
      <defs>
        <linearGradient
          id={gradient}
          x1="15"
          y1="12"
          x2="48"
          y2="52"
          gradientUnits="userSpaceOnUse"
        >
          <stop stopColor="#8DEBEB" />
          <stop offset=".5" stopColor="#A89BFF" />
          <stop offset="1" stopColor="#E5ADFF" />
        </linearGradient>
      </defs>
      <circle
        className="companion-halo"
        cx="32"
        cy="32"
        r="26"
        fill={`url(#${gradient})`}
        opacity=".09"
      />
      <g className="companion-float">
        <path
          d="M32 10C36 10 37 20 42 23C46 26 54 28 54 32C54 36 45 38 42 42C38 46 36 54 32 54C28 54 26 45 22 42C18 38 10 36 10 32C10 28 19 26 22 22C26 18 28 10 32 10Z"
          fill={`url(#${gradient})`}
          stroke="#E7E5FF"
          strokeOpacity=".65"
        />
        <g className="companion-eyes" fill="#252345">
          <ellipse cx="26" cy="31" rx="2.4" ry="3.2" />
          <ellipse cx="38" cy="31" rx="2.4" ry="3.2" />
        </g>
        <path
          d="M28 38Q32 42 36 38"
          stroke="#423764"
          strokeWidth="1.8"
          strokeLinecap="round"
        />
        <ellipse cx="21" cy="36" rx="3" ry="1.5" fill="#ED8AC5" opacity=".5" />
        <ellipse cx="43" cy="36" rx="3" ry="1.5" fill="#ED8AC5" opacity=".5" />
      </g>
      <path
        className="companion-twinkle"
        d="M51 7V15M47 11H55"
        stroke="#8DEBEB"
        strokeWidth="2"
        strokeLinecap="round"
      />
      <circle
        className="companion-twinkle companion-twinkle-late"
        cx="10"
        cy="49"
        r="2"
        fill="#D5BBFF"
      />
    </svg>
  );
}
