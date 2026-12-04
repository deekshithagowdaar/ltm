import React, { useState } from 'react';
import AppLayout from './layouts/AppLayout';
import DashboardPage from './pages/DashboardPage';
import PredictionPage from './pages/PredictionPage';
import WhatIfPage from './pages/WhatIfPage';
import RiskAnalysisPage from './pages/RiskAnalysisPage';
import RecommendationsPage from './pages/RecommendationsPage';
import ModelPerformancePage from './pages/ModelPerformancePage';
import AboutAgentPage from './pages/AboutAgentPage';

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [selectedCampaignForWhatIf, setSelectedCampaignForWhatIf] = useState(null);
  const [appliedSuggestionForWhatIf, setAppliedSuggestionForWhatIf] = useState(null);
  const [selectedCampaignId, setSelectedCampaignId] = useState(null);

  function handleNavigateToWhatIf(campaign = null, suggestion = null) {
    // Guard against accidental DOM SyntheticEvent passed as campaign
    const validCampaign = campaign && !campaign.nativeEvent ? campaign : null;
    if (validCampaign) {
      setSelectedCampaignForWhatIf(validCampaign);
      const cid = validCampaign.campaign_id || validCampaign._campaign_id || validCampaign.id;
      if (cid) setSelectedCampaignId(cid);
    }
    setAppliedSuggestionForWhatIf(suggestion ? { ...suggestion, _navId: Date.now() } : null);
    setActiveTab('what-if');
  }

  function handleNavigateToPrediction() {
    setActiveTab('prediction');
  }

  function handleCampaignSelect(campaignId, campaignData = null) {
    setSelectedCampaignId(campaignId);
    if (campaignData) {
      setSelectedCampaignForWhatIf(campaignData);
    }
  }

  // Called by PredictionPage after a successful prediction to sync campaign context
  function handlePredictionComplete(predictionResponse) {
    if (!predictionResponse) return;
    const cid = typeof predictionResponse === 'string' ? predictionResponse : predictionResponse.campaign_id;
    if (cid) setSelectedCampaignId(cid);
    if (typeof predictionResponse === 'object') {
      setSelectedCampaignForWhatIf(predictionResponse);
    }
  }

  return (
    <AppLayout activeTab={activeTab} setActiveTab={setActiveTab}>
      {activeTab === 'dashboard' && (
        <DashboardPage 
          onNavigateToPrediction={handleNavigateToPrediction}
          onNavigateToWhatIf={handleNavigateToWhatIf}
          onCampaignSelect={handleCampaignSelect}
        />
      )}
      {activeTab === 'prediction' && (
        <PredictionPage 
          onNavigateToWhatIf={handleNavigateToWhatIf}
          onPredictionComplete={handlePredictionComplete}
        />
      )}
      {activeTab === 'what-if' && (
        <WhatIfPage 
          initialCampaign={selectedCampaignForWhatIf}
          appliedSuggestion={appliedSuggestionForWhatIf}
          selectedCampaignId={selectedCampaignId}
          onCampaignSelect={handleCampaignSelect}
        />
      )}
      {activeTab === 'risks' && (
        <RiskAnalysisPage 
          onNavigateToPrediction={handleNavigateToPrediction}
          selectedCampaignId={selectedCampaignId}
          onCampaignSelect={handleCampaignSelect}
        />
      )}
      {activeTab === 'recommendations' && (
        <RecommendationsPage 
          onNavigateToWhatIf={handleNavigateToWhatIf}
          onNavigateToPrediction={handleNavigateToPrediction}
          selectedCampaignId={selectedCampaignId}
          onCampaignSelect={handleCampaignSelect}
        />
      )}
      {activeTab === 'model-performance' && (
        <ModelPerformancePage />
      )}
      {activeTab === 'about' && (
        <AboutAgentPage />
      )}
    </AppLayout>
  );
}
