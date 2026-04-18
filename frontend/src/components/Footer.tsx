export default function Footer() {
  return (
    <footer style={{ borderTop: "3px solid #000", background: "#FFFFFF" }} className="mt-auto">
      <div className="max-w-6xl mx-auto px-6 py-5 flex items-center justify-between">
        <p className="text-xs font-black uppercase tracking-widest" style={{ color: "#aaa" }}>
          &copy; {new Date().getFullYear()} Upstride
        </p>
        <p className="text-xs font-black uppercase" style={{ color: "#aaa" }}>
          Built for students
        </p>
      </div>
    </footer>
  );
}
