import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AppProvider } from "./context/AppContext";
import { Layout } from "./components/Layout";
import { DashboardPage } from "./pages/DashboardPage";
import { ScenarioBuilderPage } from "./pages/ScenarioBuilderPage";
import { CognitiveStudioPage } from "./pages/CognitiveStudioPage";
import { AgentNetworkPage } from "./pages/AgentNetworkPage";
import { MemoryExplorerPage } from "./pages/MemoryExplorerPage";
import { DecisionLabPage } from "./pages/DecisionLabPage";
import { WhatIfSimulatorPage } from "./pages/WhatIfSimulatorPage";
import { ExperimentLabPage } from "./pages/ExperimentLabPage";
import { AnalyticsPage } from "./pages/AnalyticsPage";
import { DomainLibraryPage } from "./pages/DomainLibraryPage";
import { ModelRegistryPage } from "./pages/ModelRegistryPage";
import { ReportsPage } from "./pages/ReportsPage";
import { SettingsPage } from "./pages/SettingsPage";
import { HelpPage } from "./pages/HelpPage";

export const App: React.FC = () => (
  <AppProvider>
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/scenarios" element={<ScenarioBuilderPage />} />
          <Route path="/studio" element={<CognitiveStudioPage />} />
          <Route path="/agents" element={<AgentNetworkPage />} />
          <Route path="/memory" element={<MemoryExplorerPage />} />
          <Route path="/decisions" element={<DecisionLabPage />} />
          <Route path="/what-if" element={<WhatIfSimulatorPage />} />
          <Route path="/experiments" element={<ExperimentLabPage />} />
          <Route path="/analytics" element={<AnalyticsPage />} />
          <Route path="/domains" element={<DomainLibraryPage />} />
          <Route path="/models" element={<ModelRegistryPage />} />
          <Route path="/reports" element={<ReportsPage />} />
          <Route path="/settings" element={<SettingsPage />} />
          <Route path="/help" element={<HelpPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  </AppProvider>
);

export default App;
