import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import Footer from './components/Footer';
import Home from './pages/Home';
import LiveRecognition from './pages/LiveRecognition';
import Dashboard from './pages/Dashboard';
import HistoryPage from './pages/History';
import About from './pages/About';
import { ThemeProvider, useTheme } from './context/ThemeContext';
import { fetchHealth, fetchSupportedClasses, fetchHistory, clearHistory as apiClearHistory } from './services/api';

function AppContent() {
  const { theme } = useTheme();
  const [activeTab, setActiveTab] = useState('home');
  const [backendHealth, setBackendHealth] = useState('connecting');
  const [supportedClasses, setSupportedClasses] = useState([]);
  const [history, setHistory] = useState([]);

  useEffect(() => {
    // Initial health check and class loading
    const loadSystemData = async () => {
      const health = await fetchHealth();
      setBackendHealth(health.status === 'healthy' ? 'healthy' : 'offline');

      const classData = await fetchSupportedClasses();
      if (classData.classes && classData.classes.length > 0) {
        setSupportedClasses(classData.classes);
      }

      const histData = await fetchHistory(50);
      if (histData.history) {
        setHistory(histData.history);
      }
    };

    loadSystemData();
    const interval = setInterval(loadSystemData, 15000);
    return () => clearInterval(interval);
  }, []);

  const handleRecordHistory = (record) => {
    setHistory((prev) => [record, ...prev]);
  };

  const handleClearHistory = async () => {
    await apiClearHistory();
    setHistory([]);
  };

  return (
    <div
      className={`min-h-screen ${theme.bgClass} text-slate-100 flex flex-col font-sans transition-colors duration-500 relative selection:bg-indigo-500 selection:text-white`}
      style={{ backgroundImage: theme.radialGlow }}
    >
      {/* Top Navbar */}
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        backendStatus={backendHealth}
      />

      {/* Main Page Content */}
      <main className="flex-1 relative z-10">
        {activeTab === 'home' && (
          <Home
            onStartLive={() => setActiveTab('live')}
            onNavigate={(tab) => setActiveTab(tab)}
          />
        )}
        {activeTab === 'live' && (
          <LiveRecognition onRecordHistory={handleRecordHistory} />
        )}
        {activeTab === 'dashboard' && (
          <Dashboard
            history={history}
            supportedClasses={supportedClasses}
          />
        )}
        {activeTab === 'history' && (
          <HistoryPage
            history={history}
            onClearHistory={handleClearHistory}
          />
        )}
        {activeTab === 'about' && <About />}
      </main>

      {/* Footer */}
      <Footer />
    </div>
  );
}

export default function App() {
  return (
    <ThemeProvider>
      <AppContent />
    </ThemeProvider>
  );
}
