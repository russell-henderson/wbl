import { ReactNode } from 'react';
import './AppLayout.css';

interface AppLayoutProps {
  children: ReactNode;
  currentPage: 'scan' | 'plan';
  onNavigate: (page: 'scan' | 'plan') => void;
}

export function AppLayout({ children, currentPage, onNavigate }: AppLayoutProps) {
  return (
    <div className="app-layout">
      <header className="app-header">
        <h1>WBL Studio</h1>
        <nav className="app-nav">
          <button
            className={currentPage === 'scan' ? 'active' : ''}
            onClick={() => onNavigate('scan')}
          >
            Scan
          </button>
          <button
            className={currentPage === 'plan' ? 'active' : ''}
            onClick={() => onNavigate('plan')}
          >
            Plan
          </button>
        </nav>
      </header>
      <main className="app-main">{children}</main>
    </div>
  );
}

