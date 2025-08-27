import { Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import MarketData from './pages/MarketData'
import Strategies from './pages/Strategies'
import Portfolio from './pages/Portfolio'
import Staking from './pages/Staking'

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/market-data" element={<MarketData />} />
        <Route path="/strategies" element={<Strategies />} />
        <Route path="/portfolio" element={<Portfolio />} />
        <Route path="/staking" element={<Staking />} />
      </Routes>
    </Layout>
  )
}

export default App