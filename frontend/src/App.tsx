import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import HomePage from './pages/HomePage'
import SecurePage from './pages/SecurePage'

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/secure" element={<SecurePage />} />
      </Routes>
    </Router>
  )
}

export default App
