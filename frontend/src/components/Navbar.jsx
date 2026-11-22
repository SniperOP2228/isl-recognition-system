import React, { useState } from 'react';
import { Activity, Camera, Home, History, Info, BarChart2, Palette, ChevronDown } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';

export default function Navbar({ activeTab, setActiveTab, backendStatus }) {
  const { theme, themeId, setTheme, themes } = useTheme();
  const [isThemeOpen, setIsThemeOpen] = useState(false);

  const navItems = [
    { id: 'home', label: 'Home', icon: Home },
    { id: 'live', label: 'Live Recognition', icon: Camera },
    { id: 'dashboard', label: 'Dashboard', icon: BarChart2 },
    { id: 'history', label: 'History', icon: History },
    { id: 'about', label: 'About', icon: Info },
  ];

  return (
    <header className="sticky top-0 z-50 bg-slate-950/80 backdrop-blur-xl border-b border-white/10 transition-all">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo & Title */}
          <div
            className="flex items-center space-x-3 cursor-pointer group"
            onClick={() => setActiveTab('home')}
          >
            <div className={`w-10 h-10 rounded-xl bg-gradient-to-tr ${theme.gradientBtn} flex items-center justify-center shadow-lg transition-transform group-hover:scale-105 duration-300`}>
              <Activity className="w-5 h-5 text-white" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <span className="font-extrabold text-lg text-white tracking-tight">ISL Recognizer</span>
                <span className={`hidden sm:inline-block px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider rounded-full border ${theme.badge}`}>
                  AI Studio
                </span>
              </div>
              <p className="text-[11px] text-slate-400 font-medium hidden sm:block">Indian Sign Language & Speech</p>
            </div>
          </div>

          {/* Navigation Links */}
          <nav className="hidden md:flex items-center space-x-1.5 bg-slate-900/60 p-1 rounded-xl border border-white/5">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                  className={`flex items-center space-x-2 px-3.5 py-1.5 rounded-lg text-xs font-semibold transition-all duration-200 ${
                    isActive
                      ? theme.activeNav
                      : 'text-slate-300 hover:text-white hover:bg-white/5'
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>

          {/* Right Toolbar: Theme Picker & API Status */}
          <div className="flex items-center space-x-2.5">
            {/* Color Theme Selector Dropdown */}
            <div className="relative">
              <button
                onClick={() => setIsThemeOpen(!isThemeOpen)}
                className="flex items-center space-x-1.5 px-2.5 py-1.5 rounded-xl bg-slate-900/90 border border-white/10 hover:border-white/20 text-slate-200 text-xs font-medium transition-all shadow-sm"
                title="Change UI Theme & Accent Color"
              >
                <span className={`w-2.5 h-2.5 rounded-full ${theme.dot} ring-2 ring-white/20`} />
                <span className="hidden sm:inline">{theme.name}</span>
                <ChevronDown className="w-3.5 h-3.5 text-slate-400" />
              </button>

              {isThemeOpen && (
                <div
                  className="absolute right-0 mt-2 w-48 rounded-2xl bg-slate-900/95 backdrop-blur-xl border border-white/15 shadow-2xl p-2 z-50 space-y-1 animate-in fade-in zoom-in-95 duration-150"
                  onMouseLeave={() => setIsThemeOpen(false)}
                >
                  <div className="px-2 py-1 text-[10px] font-bold uppercase tracking-wider text-slate-400">
                    Theme Palette
                  </div>
                  {Object.values(themes).map((t) => {
                    const isSelected = themeId === t.id;
                    return (
                      <button
                        key={t.id}
                        onClick={() => {
                          setTheme(t.id);
                          setIsThemeOpen(false);
                        }}
                        className={`w-full flex items-center justify-between px-2.5 py-1.5 rounded-xl text-xs font-medium transition-all ${
                          isSelected
                            ? 'bg-white/10 text-white font-semibold'
                            : 'text-slate-300 hover:text-white hover:bg-white/5'
                        }`}
                      >
                        <div className="flex items-center space-x-2">
                          <span className={`w-3 h-3 rounded-full ${t.dot}`} />
                          <span>{t.name}</span>
                        </div>
                        {isSelected && <span className="text-[10px] text-white font-bold">✓</span>}
                      </button>
                    );
                  })}
                </div>
              )}
            </div>

            {/* System Status Pill */}
            <div className="flex items-center space-x-1.5 px-2.5 py-1.5 rounded-xl bg-slate-900/90 border border-white/10 text-xs">
              <span
                className={`w-2 h-2 rounded-full ${
                  backendStatus === 'healthy'
                    ? 'bg-emerald-400 shadow-[0_0_8px_#34d399] animate-pulse'
                    : 'bg-amber-400'
                }`}
              />
              <span className="text-slate-300 font-medium text-[11px] hidden sm:inline">
                {backendStatus === 'healthy' ? 'Engine Ready' : 'Connecting...'}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Mobile Navigation Bar */}
      <div className="md:hidden flex overflow-x-auto border-t border-white/10 bg-slate-950/95 px-2 py-1.5 space-x-1">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;
          return (
            <button
              key={item.id}
              onClick={() => setActiveTab(item.id)}
              className={`flex-shrink-0 flex items-center space-x-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold ${
                isActive ? theme.activeNav : 'text-slate-400 hover:text-white'
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              <span>{item.label}</span>
            </button>
          );
        })}
      </div>
    </header>
  );
}
