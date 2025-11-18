import { useState } from 'react';
import { AppLayout } from './components/Layout/AppLayout';
import { ScanPage } from './pages/ScanPage';
import { PlanPage } from './pages/PlanPage';
import './App.css';

function App() {
  const [currentPage, setCurrentPage] = useState<'scan' | 'plan'>('scan');
  const [rootPath, setRootPath] = useState('');

  const handleScanComplete = (path: string) => {
    setRootPath(path);
    // Optionally navigate to plan page after scan
    // setCurrentPage('plan');
  };

  return (
    <AppLayout currentPage={currentPage} onNavigate={setCurrentPage}>
      {currentPage === 'scan' ? (
        <ScanPage onScanComplete={handleScanComplete} />
      ) : (
        <PlanPage rootPath={rootPath || '.'} />
      )}
    </AppLayout>
  );
}

export default App;
