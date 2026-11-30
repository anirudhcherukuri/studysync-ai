import React from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BarChart3,
  BookOpen,
  Calendar,
  CheckCircle2,
  ShieldCheck,
  Sparkles,
  Users,
  Wand2,
} from 'lucide-react';
import { useAuth } from '../hooks/useAuth';

export const LandingPage: React.FC = () => {
  const { user } = useAuth();

  return (
    <div className="min-h-screen bg-white text-slate-900">
      {/* Top Navbar */}
      <header className="sticky top-0 z-40 bg-white/90 backdrop-blur border-b border-slate-100">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-indigo-600 flex items-center justify-center shadow-md shadow-indigo-500/25">
              <BookOpen className="w-5 h-5 text-white" />
            </div>
            <span className="text-lg font-bold tracking-tight text-slate-900">StudySync AI</span>
          </div>

          <nav className="hidden md:flex items-center gap-8 text-sm font-medium text-slate-600">
            <a href="#features" className="hover:text-indigo-600 transition">Features</a>
            <a href="#how-it-works" className="hover:text-indigo-600 transition">How It Works</a>
            <a href="#benefits" className="hover:text-indigo-600 transition">Benefits</a>
          </nav>

          <div className="flex items-center gap-3">
            {user ? (
              <Link
                to="/dashboard"
                className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 transition shadow-sm"
              >
                Go to Dashboard <ArrowRight className="w-4 h-4" />
              </Link>
            ) : (
              <>
                <Link
                  to="/login"
                  className="px-4 py-2 rounded-xl text-sm font-semibold text-slate-700 hover:bg-slate-100 transition"
                >
                  Log In
                </Link>
                <Link
                  to="/register"
                  className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 transition shadow-sm"
                >
                  Get Started <ArrowRight className="w-4 h-4" />
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative overflow-hidden pt-16 pb-24 lg:pt-24 lg:pb-32 bg-gradient-to-b from-slate-50 via-white to-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-indigo-50 border border-indigo-100 text-indigo-700 text-xs font-semibold mb-6">
            <Sparkles className="w-3.5 h-3.5" />
            AI-Powered Collaborative Study Group Matcher — 100% Local & Private
          </div>
          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight text-slate-900 max-w-4xl mx-auto leading-[1.12]">
            Find Your Ideal Study Partners.{' '}
            <span className="text-indigo-600">Master Every Subject Together.</span>
          </h1>
          <p className="mt-6 text-lg sm:text-xl text-slate-600 max-w-2xl mx-auto leading-relaxed">
            StudySync AI pairs college students using a multi-factor compatibility engine—matching
            subjects, learning goals, availability, skill levels, and collaboration preferences.
          </p>
          <div className="mt-9 flex flex-col sm:flex-row items-center justify-center gap-4">
            <Link
              to="/register"
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-7 py-3.5 rounded-xl bg-indigo-600 text-white font-semibold hover:bg-indigo-700 transition shadow-lg shadow-indigo-600/25"
            >
              Create Free Student Account <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              to="/login"
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-7 py-3.5 rounded-xl bg-white text-slate-800 font-semibold border border-slate-200 hover:bg-slate-50 transition"
            >
              Sign In / Try Demo Student
            </Link>
          </div>

          {/* Product Overview Metrics */}
          <div className="mt-16 grid grid-cols-2 lg:grid-cols-4 gap-4 max-w-4xl mx-auto">
            {[
              { label: 'Matching Factors', value: '5 Weighted Signals' },
              { label: 'AI Study Plans', value: '7-Day Roadmaps' },
              { label: 'Demo Community', value: '25+ Student Profiles' },
              { label: 'Architecture', value: '100% Local SQLite' },
            ].map((item) => (
              <div
                key={item.label}
                className="p-5 rounded-2xl bg-white border border-slate-200/80 shadow-sm text-left"
              >
                <p className="text-xs font-semibold uppercase tracking-wider text-indigo-600">
                  {item.label}
                </p>
                <p className="mt-1.5 text-lg font-bold text-slate-900">{item.value}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="py-20 bg-slate-50 border-t border-slate-100">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto mb-14">
            <h2 className="text-3xl font-bold text-slate-900">Everything Needed for Collaborative Learning</h2>
            <p className="mt-3 text-slate-600">
              Built like a modern SaaS workspace so you can focus on learning, not logistics.
            </p>
          </div>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {[
              {
                icon: Sparkles,
                title: 'Smart Matching Engine',
                desc: 'Dynamic weighted scoring across Subject (30%), Goals (25%), Availability (20%), Skill (15%), and Preference (10%).',
              },
              {
                icon: Users,
                title: 'Study Group Management',
                desc: 'Create or join topic-focused groups, track group milestones, manage capacity, and view member profiles.',
              },
              {
                icon: Wand2,
                title: 'Local AI Study Planner',
                desc: 'Generate structured 7-day study plans with daily topics, solo exercises, and group activities—zero external API keys.',
              },
              {
                icon: Calendar,
                title: 'Weekly Study Schedule',
                desc: 'Plan solo or group sessions with date/time pickers and automatically log hours when sessions complete.',
              },
              {
                icon: BarChart3,
                title: 'Progress Analytics',
                desc: 'Visualize weekly study hours, subject-wise effort, completed sessions, and learning goals with interactive charts.',
              },
              {
                icon: ShieldCheck,
                title: 'Private & Secure Auth',
                desc: 'Local JWT authentication with bcrypt password hashing and persistent SQLite storage on your machine.',
              },
            ].map((feat) => (
              <div
                key={feat.title}
                className="p-6 rounded-2xl bg-white border border-slate-200/80 shadow-sm hover:shadow-md hover:-translate-y-0.5 transition"
              >
                <div className="w-11 h-11 rounded-xl bg-indigo-50 text-indigo-600 flex items-center justify-center mb-4">
                  <feat.icon className="w-5 h-5" />
                </div>
                <h3 className="text-lg font-bold text-slate-900">{feat.title}</h3>
                <p className="mt-2 text-sm text-slate-600 leading-relaxed">{feat.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto mb-14">
            <h2 className="text-3xl font-bold text-slate-900">How StudySync AI Works</h2>
            <p className="mt-3 text-slate-600">Go from solo studying to a synchronized study squad in minutes.</p>
          </div>
          <div className="grid md:grid-cols-3 gap-8">
            {[
              {
                step: '01',
                title: 'Set Your Profile & Preferences',
                desc: 'Add your subjects, learning goals, skill level, and weekly availability slots.',
              },
              {
                step: '02',
                title: 'Review Ranked Matches',
                desc: 'Inspect compatibility percentages, shared subjects, and clear explanations for every peer.',
              },
              {
                step: '03',
                title: 'Collaborate & Track Progress',
                desc: 'Send partner requests, join study groups, generate 7-day AI plans, and track your hours.',
              },
            ].map((s) => (
              <div key={s.step} className="p-6 rounded-2xl bg-slate-50 border border-slate-200/70">
                <span className="text-sm font-extrabold text-indigo-600">{s.step}</span>
                <h3 className="mt-2 text-xl font-bold text-slate-900">{s.title}</h3>
                <p className="mt-2 text-sm text-slate-600 leading-relaxed">{s.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Benefits */}
      <section id="benefits" className="py-20 bg-slate-900 text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 grid lg:grid-cols-2 gap-12 items-center">
          <div>
            <h2 className="text-3xl font-bold">Why Students Choose StudySync AI</h2>
            <p className="mt-4 text-slate-300 leading-relaxed">
              Consistent peer accountability dramatically improves retention and project completion.
              StudySync AI removes the friction of finding committed, schedule-compatible peers.
            </p>
            <ul className="mt-6 space-y-3">
              {[
                'Transparent match explanations—no black-box recommendations',
                'Excludes blocked or rejected peers automatically',
                'Instant 7-day study roadmaps tailored to your skill level',
                'Runs 100% locally with zero cloud fees or external API keys',
              ].map((b) => (
                <li key={b} className="flex items-center gap-3 text-sm text-slate-200">
                  <CheckCircle2 className="w-5 h-5 text-indigo-400 shrink-0" />
                  <span>{b}</span>
                </li>
              ))}
            </ul>
          </div>
          <div className="p-8 rounded-3xl bg-slate-800/80 border border-slate-700">
            <p className="text-xs font-semibold uppercase tracking-wider text-indigo-400">Ready to start?</p>
            <h3 className="mt-2 text-2xl font-bold">Explore with 25 Pre-Seeded Students</h3>
            <p className="mt-2 text-sm text-slate-300">
              Sign in with the demo account or register your own student profile right away.
            </p>
            <div className="mt-6 flex flex-wrap gap-3">
              <Link
                to="/register"
                className="px-5 py-3 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-sm font-semibold transition"
              >
                Create Account
              </Link>
              <Link
                to="/login"
                className="px-5 py-3 rounded-xl bg-slate-700 hover:bg-slate-600 text-sm font-semibold transition"
              >
                Sign In
              </Link>
            </div>
          </div>
        </div>
      </section>

      <footer className="py-8 bg-slate-950 text-slate-400 text-center text-xs">
        StudySync AI — AI-Powered Collaborative Study Group Matcher (Local Edition)
      </footer>
    </div>
  );
};
