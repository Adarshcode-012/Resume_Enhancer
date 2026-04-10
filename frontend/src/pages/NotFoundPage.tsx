import { Link } from "react-router-dom";

export default function NotFoundPage() {
  return (
    <div className="max-w-3xl mx-auto px-6 py-20 text-center animate-fade-in-up">
      <div className="text-6xl mb-6">🔍</div>
      <h1 className="text-3xl font-bold mb-4">Page Not Found</h1>
      <p className="text-text-secondary mb-8">
        The page you&apos;re looking for doesn&apos;t exist.
      </p>
      <Link
        to="/"
        className="inline-flex px-6 py-3 rounded-xl gradient-primary text-white font-semibold hover:opacity-90 transition-opacity"
      >
        Back to Home
      </Link>
    </div>
  );
}
