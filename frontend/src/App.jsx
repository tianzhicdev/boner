import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Home from './pages/Home'
import Unsubscribe from './pages/Unsubscribe'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/unsubscribe/:id" element={<Unsubscribe />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
