import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { Layout } from '@/components/Common/Layout'
import { OverviewPage } from '@/pages/Overview'
import { PatientsPage } from '@/pages/Patients'
import { ScenariosPage } from '@/pages/Scenarios'
import { ResourcesPage } from '@/pages/Resources'
import { AuditPage } from '@/pages/Audit'

export default function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<OverviewPage />} />
          <Route path="/patients" element={<PatientsPage />} />
          <Route path="/scenarios" element={<ScenariosPage />} />
          <Route path="/resources" element={<ResourcesPage />} />
          <Route path="/audit" element={<AuditPage />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  )
}
