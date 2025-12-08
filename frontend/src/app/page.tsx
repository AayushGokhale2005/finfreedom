import Link from "next/link";
import { FaChartLine, FaRobot, FaNewspaper, FaShieldAlt } from "react-icons/fa";

export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-950 via-gray-900 to-gray-950">
      {/* Hero Section */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20 pb-16">
        <div className="text-center">
          <h1 className="text-5xl md:text-6xl font-bold text-white mb-6">
            Welcome to <span className="text-blue-400">FinFreedom</span>
          </h1>
          <p className="text-xl text-gray-300 mb-8 max-w-3xl mx-auto">
            Your intelligent stock investment platform powered by AI. Get personalized recommendations,
            track market sentiment, and make informed investment decisions.
          </p>
          <div className="flex gap-4 justify-center">
            <Link
              href="/signup"
              className="bg-blue-600 text-white px-8 py-3 rounded-lg hover:bg-blue-700 transition font-medium text-lg shadow-lg"
            >
              Get Started
            </Link>
            <Link
              href="/login"
              className="bg-gray-800 text-blue-400 border-2 border-blue-400 px-8 py-3 rounded-lg hover:bg-gray-700 transition font-medium text-lg"
            >
              Sign In
            </Link>
          </div>
        </div>
      </div>

      {/* Features Section */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <h2 className="text-3xl font-bold text-center text-white mb-12">
          Why Choose FinFreedom?
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
          <div className="bg-gray-900 rounded-lg shadow-lg p-6 text-center hover:shadow-xl transition border border-gray-800">
            <div className="bg-blue-900 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
              <FaChartLine className="text-blue-400 text-3xl" />
            </div>
            <h3 className="text-xl font-bold text-white mb-2">Real-Time Data</h3>
            <p className="text-gray-400">
              Access live stock prices and market data from Yahoo Finance
            </p>
          </div>

          <div className="bg-gray-900 rounded-lg shadow-lg p-6 text-center hover:shadow-xl transition border border-gray-800">
            <div className="bg-green-900 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
              <FaRobot className="text-green-400 text-3xl" />
            </div>
            <h3 className="text-xl font-bold text-white mb-2">AI Recommendations</h3>
            <p className="text-gray-400">
              Get personalized stock recommendations based on your preferences
            </p>
          </div>

          <div className="bg-gray-900 rounded-lg shadow-lg p-6 text-center hover:shadow-xl transition border border-gray-800">
            <div className="bg-purple-900 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
              <FaNewspaper className="text-purple-400 text-3xl" />
            </div>
            <h3 className="text-xl font-bold text-white mb-2">Sentiment Analysis</h3>
            <p className="text-gray-400">
              NLP-powered analysis of news articles and social media sentiment
            </p>
          </div>

          <div className="bg-gray-900 rounded-lg shadow-lg p-6 text-center hover:shadow-xl transition border border-gray-800">
            <div className="bg-orange-900 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
              <FaShieldAlt className="text-orange-400 text-3xl" />
            </div>
            <h3 className="text-xl font-bold text-white mb-2">Secure & Reliable</h3>
            <p className="text-gray-400">
              Bank-level security with Firebase authentication
            </p>
          </div>
        </div>
      </div>

      {/* CTA Section */}
      <div className="bg-blue-600 text-white py-16 mt-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl md:text-4xl font-bold mb-4">
            Ready to Start Your Investment Journey?
          </h2>
          <p className="text-xl mb-8 text-blue-100">
            Join thousands of investors making smarter decisions with FinFreedom
          </p>
          <Link
            href="/signup"
            className="inline-block bg-white text-blue-600 px-8 py-3 rounded-lg hover:bg-gray-100 transition font-medium text-lg shadow-lg"
          >
            Create Free Account
          </Link>
        </div>
      </div>
    </div>
  );
}
