"""
Campaign Intelligence Studio - Concrete Campaign Improvement Service
Agent 4: Campaign Performance Prediction Agent
LTIMindtree GenAI Internship
"""

from typing import List, Optional
from schemas.campaign import CampaignInput, ImprovementSuggestion, PredictionInterval, RiskFlag

class SuggestionService:
    """
    Generates targeted, actionable optimization recommendations derived from
    campaign inputs, XGBoost model predictions (Reach, CTR, Conversions), and triggered risks.
    """
    @staticmethod
    def generate_suggestions(
        campaign: CampaignInput,
        predicted_reach: PredictionInterval,
        predicted_ctr: PredictionInterval,
        predicted_conversions: PredictionInterval,
        risks: List[RiskFlag]
    ) -> List[ImprovementSuggestion]:
        suggestions: List[ImprovementSuggestion] = []
        risk_ids = {r.risk_id for r in risks}
        daily_spend = campaign.budget / max(campaign.campaign_duration, 1)

        # Suggestion 1: Creative Format Upgrade (static format or low predicted CTR)
        if campaign.creative_type in ["Static Image", "Text/Article"]:
            ctr_note = (
                f" This also addresses the triggered Sub-Par Predicted CTR risk ({predicted_ctr.value:.2f}%)."
                if "RISK-06-LOW-ENGAGEMENT-ESTIMATE" in risk_ids else ""
            )
            fatigue_note = (
                f" Upgrading away from '{campaign.creative_type}' also mitigates Long Duration Creative Fatigue across {campaign.campaign_duration} days."
                if "RISK-04-CREATIVE-FATIGUE" in risk_ids else ""
            )
            suggestions.append(ImprovementSuggestion(
                suggestion_id="SUGG-01-CREATIVE-UPGRADE",
                title="Upgrade Creative Asset to Interactive Video",
                reason=(
                    f"Current '{campaign.creative_type}' format on {campaign.channel} yields an XGBoost-predicted CTR of {predicted_ctr.value:.2f}%, "
                    f"reach of {predicted_reach.value:,.0f}, and {predicted_conversions.value:,.0f} conversions."
                    f"{ctr_note}{fatigue_note}"
                ),
                expected_impact="Industry benchmark: Video formats typically achieve +18% to +32% higher CTR than static assets (test in What-If for model prediction)",
                priority="High" if (predicted_ctr.value < 1.10 or "RISK-04-CREATIVE-FATIGUE" in risk_ids) else "Medium",
                suggested_parameter="creative_type",
                suggested_value="Video"
            ))
        elif "RISK-06-LOW-ENGAGEMENT-ESTIMATE" in risk_ids and campaign.creative_type != "Video":
            suggestions.append(ImprovementSuggestion(
                suggestion_id="SUGG-01B-LOW-CTR-CREATIVE",
                title="Switch Creative Format to Video to Lift Engagement",
                reason=(
                    f"Predicted CTR is {predicted_ctr.value:.2f}% (below the 1.10% risk threshold) using '{campaign.creative_type}' on {campaign.channel}. "
                    f"Switching to Video increases engagement velocity and downstream conversions (currently {predicted_conversions.value:,.0f})."
                ),
                expected_impact="Industry benchmark: Video assets often lift below-benchmark CTR by +15% to +25% (test in What-If for model prediction)",
                priority="High",
                suggested_parameter="creative_type",
                suggested_value="Video"
            ))

        # Suggestion 2: Channel Reallocation or LinkedIn Budget Liquidity
        if "RISK-05-CHANNEL-MISMATCH" in risk_ids or (
            campaign.channel == "LinkedIn" and campaign.target_audience == "Young Adults 18-24" and campaign.industry in ["Retail", "E-commerce"]
        ):
            suggestions.append(ImprovementSuggestion(
                suggestion_id="SUGG-02C-CHANNEL-ALIGNMENT",
                title="Reallocate Channel from LinkedIn to Instagram",
                reason=(
                    f"Triggered Channel-Audience Inefficiency risk: running {campaign.industry} campaigns targeting {campaign.target_audience} "
                    f"on LinkedIn leads to elevated acquisition costs (current prediction: {predicted_conversions.value:,.0f} conversions at {predicted_ctr.value:.2f}% CTR)."
                ),
                expected_impact="Industry benchmark: Aligning 18-24 retail/e-commerce to Instagram typically improves conversion efficiency and lowers CPC",
                priority="High",
                suggested_parameter="channel",
                suggested_value="Instagram"
            ))
        elif campaign.channel == "Facebook" and campaign.industry in ["E-commerce", "Retail"] and campaign.target_audience in ["Young Adults 18-24", "Working Professionals 25-34"]:
            suggestions.append(ImprovementSuggestion(
                suggestion_id="SUGG-02-CHANNEL-PIVOT",
                title="Transition Channel from Facebook to Instagram",
                reason=(
                    f"For {campaign.industry} targeting {campaign.target_audience} (currently predicting {predicted_reach.value:,.0f} reach and {predicted_conversions.value:,.0f} conversions on Facebook), "
                    f"Instagram delivers stronger visual discovery and conversion affinity."
                ),
                expected_impact="Industry benchmark: +12% to +20% conversion gain for visual retail/e-commerce cohorts on Instagram (test in What-If for model prediction)",
                priority="Medium",
                suggested_parameter="channel",
                suggested_value="Instagram"
            ))
        elif campaign.channel == "LinkedIn" and (campaign.budget < 2500 or daily_spend < 50 or "RISK-03-LINKEDIN-UNDERFUNDED" in risk_ids):
            recommended_budget = float(max(3000, round(campaign.campaign_duration * 75, -2)))
            if recommended_budget > campaign.budget:
                suggestions.append(ImprovementSuggestion(
                    suggestion_id="SUGG-02B-LINKEDIN-BUDGET",
                    title="Increase Budget to Meet LinkedIn B2B Liquidity Threshold",
                    reason=(
                        f"LinkedIn delivery currently runs at ${daily_spend:,.1f}/day (${campaign.budget:,.0f} over {campaign.campaign_duration} days), "
                        f"triggering LinkedIn B2B Budget Starvation risk and limiting predicted conversions to {predicted_conversions.value:,.0f}."
                    ),
                    expected_impact="Industry benchmark: Meeting LinkedIn's >=$75/day threshold stabilizes auction delivery and exits the learning phase",
                    priority="High",
                    suggested_parameter="budget",
                    suggested_value=recommended_budget
                ))

        # Suggestion 3: Audience Expansion (Narrow audience / saturation risk)
        if ("RISK-01-NARROW-AUDIENCE" in risk_ids) or (campaign.target_audience_size < 300000 and campaign.budget > 2000):
            expanded_size = float(round(max(campaign.target_audience_size * 2.5, 350000), -3))
            suggestions.append(ImprovementSuggestion(
                suggestion_id="SUGG-03-AUDIENCE-EXPANSION",
                title="Expand Addressable Audience with Lookalike Modeling",
                reason=(
                    f"An addressable audience of {campaign.target_audience_size:,.0f} with ${campaign.budget:,.0f} budget on {campaign.channel} "
                    f"(predicted reach: {predicted_reach.value:,.0f}) risks rapid frequency saturation."
                ),
                expected_impact="Industry benchmark: Expanding audience scale reduces ad fatigue and supports broader reach efficiency (test in What-If for model prediction)",
                priority="High" if "RISK-01-NARROW-AUDIENCE" in risk_ids else "Medium",
                suggested_parameter="target_audience_size",
                suggested_value=expanded_size
            ))

        # Suggestion 4: Seasonality Optimization (Q4 Clash)
        if campaign.seasonality == "Q4 Holiday/BFCM" and campaign.competitor_activity in ["High", "Intense Clash"]:
            suggestions.append(ImprovementSuggestion(
                suggestion_id="SUGG-04-FLIGHT-OPTIMIZATION",
                title="Shift Flight Window Out of Peak Q4 Auction Congestion",
                reason=(
                    f"Launching on {campaign.channel} during Q4 Holiday/BFCM under '{campaign.competitor_activity}' competitor pressure "
                    f"triggers peak-season bidding inflation (predicted conversions: {predicted_conversions.value:,.0f})."
                ),
                expected_impact="Industry benchmark: Shifting away from peak BFCM congestion can reduce effective CPM by 15-25% (test in What-If for model prediction)",
                priority="High",
                suggested_parameter="seasonality",
                suggested_value="Q3 Back-to-School"
            ))

        # Suggestion 5: Flight Duration / Pacing Concentration
        if campaign.campaign_duration > 30 and (daily_spend < 100 or "RISK-04-CREATIVE-FATIGUE" in risk_ids):
            suggestions.append(ImprovementSuggestion(
                suggestion_id="SUGG-05-DURATION-PACING",
                title="Tighten Flight Duration to Concentrate Daily Spend",
                reason=(
                    f"Spreading ${campaign.budget:,.0f} across {campaign.campaign_duration} days yields ${daily_spend:,.1f}/day on {campaign.channel}, "
                    f"increasing fatigue risk and diluting auction pacing (current reach: {predicted_reach.value:,.0f})."
                ),
                expected_impact="Industry benchmark: Concentrating spend into a 21-day flight improves daily pacing density and limits creative decay",
                priority="Medium",
                suggested_parameter="campaign_duration",
                suggested_value=21
            ))

        return suggestions[:3]
