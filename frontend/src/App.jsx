import React, { useState } from 'react';
import LoginPage from './LoginPage.jsx';
import Dashboard from './Dashboard.jsx';

function App() {
  const [authenticated, setAuthenticated] = useState(false);

  return (
    <div className="app-shell">
      {authenticated ? (
        <Dashboard onLogout={() => setAuthenticated(false)} />
      ) : (
        <LoginPage onLoginSuccess={() => setAuthenticated(true)} />
      )}
    </div>
  );
}

export default App;
