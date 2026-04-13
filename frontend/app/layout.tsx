import Nav from "../components/Nav";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body
        style={{
          fontFamily: "system-ui, -apple-system, Segoe UI, Roboto, sans-serif",
          margin: 0,
          backgroundColor: "#050508",
          color: "#f9fafb",
        }}
      >
        <Nav />
        <div
          style={{
            padding: 16,
            maxWidth: 1200,
            margin: "0 auto",
          }}
        >
          {children}
        </div>
      </body>
    </html>
  );
}
