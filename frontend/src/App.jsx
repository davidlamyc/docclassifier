import { BrowserRouter, Routes, Route } from "react-router-dom";
import AppLayout from "./components/layout/AppLayout";
import ClassificationsPage from "./pages/ClassificationsPage";
import TrainingPage from "./pages/TrainingPage";
import InferencePage from "./pages/InferencePage";
import ResultsPage from "./pages/ResultsPage";

export default function App() {
  return (
    <BrowserRouter>
      <AppLayout>
        <Routes>
          <Route path="/" element={<ClassificationsPage />} />
          <Route path="/training" element={<TrainingPage />} />
          <Route path="/inference" element={<InferencePage />} />
          <Route path="/results" element={<ResultsPage />} />
        </Routes>
      </AppLayout>
    </BrowserRouter>
  );
}
