"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";

const links = [
  { href: "/", label: "Home" },
  { href: "/settings", label: "Pipeline & Settings" },
  { href: "/fairness", label: "Fairness" },
  { href: "/calibration", label: "Calibration" },
  { href: "/routing", label: "Sensitivity & Routing" },
  { href: "/review", label: "Human Review" },
];

export default function Nav() {
  const path = usePathname();
  return (
    <div
      style={{
        display: "flex",
        gap: 12,
        padding: 12,
        borderBottom: "1px solid #0f172a",
        backgroundColor: "#020617",
        position: "sticky",
        top: 0,
        zIndex: 20,
      }}
    >
      {links.map(l => (
        <Link key={l.href} href={l.href}
          style={{
            textDecoration: "none",
            padding: "6px 12px",
            borderRadius: 999,
            border: path === l.href ? "1px solid #38bdf8" : "1px solid #1e293b",
            color: path === l.href ? "#e0f2fe" : "#cbd5f5",
            backgroundColor: path === l.href ? "rgba(56, 189, 248, 0.1)" : "transparent",
            fontSize: 13,
            fontWeight: path === l.href ? 600 : 500,
          }}
        >
          {l.label}
        </Link>
      ))}
    </div>
  );
}
