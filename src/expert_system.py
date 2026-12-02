"""
Rule-Based Expert System Module
Implements formal IF-THEN inference engine, configurable thresholds, explainable rule triggers,
and automated conservation and early warning recommendations.
"""

from typing import Dict, Any, List, Optional

# Default CGWB-aligned hydrogeological depth thresholds (in mbgl)
DEFAULT_THRESHOLDS = {
    "safe_max": 5.0,        # 0 to 5 mbgl: Shallow water table, safe
    "moderate_max": 10.0,   # 5 to 10 mbgl: Moderate depth, needs monitoring
    "low_max": 20.0,        # 10 to 20 mbgl: Deep water table, low availability
    "critical_threshold": 20.0  # > 20 mbgl: Severe depletion / over-exploited
}

class GroundwaterExpertSystem:
    """
    Inference Engine implementing Rule 1 to Rule 7+ for groundwater classification
    and advisory dispatch with transparent rule traces.
    """
    def __init__(self, thresholds: Optional[Dict[str, float]] = None):
        self.thresholds = thresholds or DEFAULT_THRESHOLDS.copy()

    def update_thresholds(self, safe: float, moderate: float, low: float, critical: float):
        """Allows dynamic configuration of hydrogeological thresholds."""
        self.thresholds = {
            "safe_max": safe,
            "moderate_max": moderate,
            "low_max": low,
            "critical_threshold": critical
        }

    def evaluate_condition(
        self,
        current_depth: float,
        predicted_depth: Optional[float] = None,
        trend_direction: str = "Stable",
        rate_of_decline: float = 0.0
    ) -> Dict[str, Any]:
        """
        Executes formal IF-THEN inference on groundwater state.
        
        Args:
            current_depth: Current observation in mbgl.
            predicted_depth: Future forecasted level in mbgl.
            trend_direction: 'Depleting', 'Recharging', or 'Stable'.
            rate_of_decline: Annual or horizon change in mbgl.
            
        Returns:
            Dict containing classification, triggered rules list, explanation,
            alert level, and actionable mitigation measures.
        """
        safe_limit = self.thresholds["safe_max"]
        mod_limit = self.thresholds["moderate_max"]
        low_limit = self.thresholds["low_max"]
        crit_limit = self.thresholds["critical_threshold"]

        effective_future_depth = predicted_depth if predicted_depth is not None else current_depth

        triggered_rules = []
        recommendations = []
        explanations = []

        # Classification based on current and projected depth
        # Note: In mbgl, larger values indicate greater depletion
        if effective_future_depth > crit_limit or current_depth > crit_limit:
            classification = "CRITICAL"
            badge_color = "#D90429"
            alert_type = "critical"
            rule_id = "RULE 4"
            rule_text = (
                f"IF groundwater depth ({effective_future_depth:.2f} mbgl) > critical threshold "
                f"({crit_limit:.1f} mbgl) THEN classify as CRITICAL."
            )
            triggered_rules.append({
                "rule_id": rule_id,
                "name": "Critical Aquifer Depletion Rule",
                "condition": f"Depth {effective_future_depth:.2f} mbgl > {crit_limit:.1f} mbgl",
                "action": "Classify condition as CRITICAL and trigger urgent conservation."
            })
            explanations.append(
                f"The aquifer depth has breached the critical threshold of {crit_limit:.1f} mbgl. "
                "Pumping exceeds sustainable natural recharge, risking borewell desiccation."
            )
        elif effective_future_depth > mod_limit:
            classification = "LOW"
            badge_color = "#EA580C"
            alert_type = "low"
            rule_id = "RULE 3"
            rule_text = (
                f"IF groundwater depth ({effective_future_depth:.2f} mbgl) > moderate threshold "
                f"({mod_limit:.1f} mbgl) AND <= low-level limit ({low_limit:.1f} mbgl) THEN classify as LOW."
            )
            triggered_rules.append({
                "rule_id": rule_id,
                "name": "Low Availability Rule",
                "condition": f"{mod_limit:.1f} mbgl < Depth {effective_future_depth:.2f} mbgl <= {low_limit:.1f} mbgl",
                "action": "Classify condition as LOW and advise recharge interventions."
            })
            explanations.append(
                f"Groundwater availability is low. The water table lies between {mod_limit:.1f} and {low_limit:.1f} mbgl, "
                "indicating stressed storage requiring intervention."
            )
        elif effective_future_depth > safe_limit:
            classification = "MODERATE"
            badge_color = "#CA8A04"
            alert_type = "moderate"
            rule_id = "RULE 2"
            rule_text = (
                f"IF groundwater depth ({effective_future_depth:.2f} mbgl) > safe threshold "
                f"({safe_limit:.1f} mbgl) AND <= moderate threshold ({mod_limit:.1f} mbgl) THEN classify as MODERATE."
            )
            triggered_rules.append({
                "rule_id": rule_id,
                "name": "Moderate Depth Monitoring Rule",
                "condition": f"{safe_limit:.1f} mbgl < Depth {effective_future_depth:.2f} mbgl <= {mod_limit:.1f} mbgl",
                "action": "Classify condition as MODERATE and recommend regulated extraction."
            })
            explanations.append(
                f"Groundwater levels are moderate ({effective_future_depth:.2f} mbgl). "
                "The aquifer is in acceptable health but should be monitored against excessive withdrawal."
            )
        else:
            classification = "SAFE"
            badge_color = "#2D6A4F"
            alert_type = "safe"
            rule_id = "RULE 1"
            rule_text = (
                f"IF groundwater depth ({effective_future_depth:.2f} mbgl) <= safe threshold "
                f"({safe_limit:.1f} mbgl) THEN classify as SAFE."
            )
            triggered_rules.append({
                "rule_id": rule_id,
                "name": "Safe Groundwater Equilibrium Rule",
                "condition": f"Depth {effective_future_depth:.2f} mbgl <= {safe_limit:.1f} mbgl",
                "action": "Classify condition as SAFE and promote standard stewardship."
            })
            explanations.append(
                f"Groundwater depth is {effective_future_depth:.2f} mbgl, comfortably within the safe limit "
                f"(<= {safe_limit:.1f} mbgl). Aquifer storage is robust."
            )

        # RULE 5: Critical Action Trigger
        if classification == "CRITICAL":
            triggered_rules.append({
                "rule_id": "RULE 5",
                "name": "Critical Emergency Protocol",
                "condition": "status == 'CRITICAL'",
                "action": "Generate immediate warning and enforce reduction in extraction."
            })
            recommendations.extend([
                "🚨 CRITICAL ALERT: Impose immediate 30-50% curtailment on commercial and industrial groundwater extraction.",
                "🚫 Moratorium on drilling new deep tubewells or borewells in this sector.",
                "🌾 Transition immediately to low-water crops (millets, pulses) instead of flood-irrigated paddy or sugarcane.",
                "💧 Activate emergency municipal surface water allocation pipelines."
            ])
        elif classification == "LOW":
            recommendations.extend([
                "⚠️ Mandate micro-irrigation systems (drip and sprinkler) for all agricultural holdings.",
                "🏗️ Expedite check dam construction and percolation pond desiltation before monsoon onset.",
                "📉 Enforce volumetric groundwater metering for industrial and bulk domestic users."
            ])
        elif classification == "MODERATE":
            recommendations.extend([
                "📋 Maintain continuous digital water level recorder (DWLR) monitoring.",
                "💧 Practice rational irrigation scheduling during night hours to minimize evaporative losses.",
                "🌿 Encourage community farm ponds and soil moisture conservation techniques."
            ])
        else:  # SAFE
            recommendations.extend([
                "✅ Maintain sustainable water management and adhere to approved water budgets.",
                "🌱 Preserve natural catchment areas, wetlands, and recharge floodplains.",
                "🔄 Conduct periodic water quality and salinity testing."
            ])

        # RULE 6: Persistent Declining Trend Trigger
        if trend_direction == "Depleting":
            triggered_rules.append({
                "rule_id": "RULE 6",
                "name": "Continuous Depletion Advisory Rule",
                "condition": "trend == 'Depleting'",
                "action": "Recommend rooftop rainwater harvesting and artificial recharge."
            })
            recommendations.append(
                "🌧️ RECHARGE DIRECTIVE: Persistent water table decline detected. Mandate Rooftop Rainwater Harvesting (RTRWH) "
                "across all government, commercial, and residential plots > 300 sq.m."
            )
            explanations.append(
                "Trend analysis confirms increasing depth to water table over time, signaling a negative recharge balance."
            )

        # RULE 7: Positive Improvement Trigger
        if trend_direction == "Recharging":
            triggered_rules.append({
                "rule_id": "RULE 7",
                "name": "Aquifer Recovery Rule",
                "condition": "trend == 'Recharging'",
                "action": "Display positive recovery message and verify seasonal recharge."
            })
            recommendations.append(
                "🌟 POSITIVE STATUS: Water table demonstrates rising trend (recharge phase). "
                "Ensure local watershed structures prevent surface runoff and maintain subterranean storage."
            )
            explanations.append(
                "Trend analysis indicates favorable water table rise (decreasing mbgl), likely driven by seasonal monsoon recharge."
            )

        # Synthesize primary alert banner message
        if classification == "CRITICAL":
            alert_message = (
                "Critical Alert: Predicted groundwater conditions have reached the configured critical threshold. "
                "Immediate groundwater conservation measures are recommended."
            )
        elif classification == "LOW":
            alert_message = (
                "Warning: Groundwater availability is declining. "
                "Consider rainwater harvesting and groundwater recharge."
            )
        elif classification == "MODERATE":
            alert_message = (
                "Groundwater levels require monitoring. Avoid unnecessary water extraction."
            )
        else:
            alert_message = (
                "Groundwater conditions are currently within the configured safe range. "
                "Continue sustainable water management."
            )

        return {
            "classification": classification,
            "badge_color": badge_color,
            "alert_type": alert_type,
            "alert_message": alert_message,
            "primary_rule": rule_id,
            "primary_rule_text": rule_text,
            "triggered_rules": triggered_rules,
            "explanations": explanations,
            "recommendations": recommendations,
            "thresholds_used": self.thresholds
        }
