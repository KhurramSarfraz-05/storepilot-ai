import { createRoot } from 'react-dom/client'
import App from './App.jsx'
import Admin from './admin.jsx'
import './index.css'

const Page = window.location.hash === '#admin' ? Admin : App
createRoot(document.getElementById('root')).render(<Page />)