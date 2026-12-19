import { createRoot } from 'react-dom/client';
import { App } from './App';
import './ui/ui.css';

// No StrictMode: in development it mounts everything twice, and the whole world (300 MB) was downloaded twice.
createRoot(document.getElementById('root')!).render(<App />);
