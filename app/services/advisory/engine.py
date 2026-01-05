"""
Rule-based Advisory Engine.
Deterministic advisory selection based on farmer responses.
No ML or free-form generation in MVP (as per advisory_rules.md).
"""

from typing import Any

from app.core.logging import get_logger
from app.models import Language, Advisory, AdvisoryCategory

logger = get_logger(__name__)


class AdvisoryRule:
    """Represents a single advisory rule."""

    def __init__(
        self,
        rule_id: str,
        condition: callable,
        advisory_id: str,
        category: AdvisoryCategory,
        priority: int = 0,
    ):
        self.rule_id = rule_id
        self.condition = condition
        self.advisory_id = advisory_id
        self.category = category
        self.priority = priority

    def matches(self, context: dict[str, Any]) -> bool:
        """Check if this rule matches the given context."""
        try:
            return self.condition(context)
        except Exception:
            return False


class AdvisoryEngine:
    """
    Rule-based advisory engine.
    Selects advisories based on farmer responses using deterministic rules.
    """

    # Advisory content in multiple languages
    ADVISORY_CONTENT = {
        "ADV_SEED_001": {
            "category": AdvisoryCategory.SEED_AVAILABILITY,
            "duration_sec": 35,
            "content": {
                Language.KANNADA: "ಬಿತ್ತನೆ ಬೀಜ ಸಿಗದಿದ್ದರೆ, ನಿಮ್ಮ ಸಮೀಪದ ಕೃಷಿ ಕೇಂದ್ರ ಅಥವಾ ರೈತ ಸಂಘವನ್ನು ಸಂಪರ್ಕಿಸಿ. ಸರ್ಕಾರಿ ಸಹಾಯಧನ ಬೀಜಗಳ ಬಗ್ಗೆ ವಿಚಾರಿಸಿ.",
                Language.HINDI: "अगर बीज उपलब्ध नहीं है, तो अपने नजदीकी कृषि केंद्र या किसान संघ से संपर्क करें। सरकारी सब्सिडी वाले बीजों के बारे में पूछें।",
                Language.MARATHI: "जर बियाणे उपलब्ध नसेल, तर तुमच्या जवळच्या कृषी केंद्र किंवा शेतकरी संघाशी संपर्क साधा. सरकारी अनुदानित बियाण्यांबद्दल विचारा.",
                Language.TELUGU: "విత్తనాలు అందుబాటులో లేకపోతే, మీ సమీపంలోని వ్యవసాయ కేంద్రం లేదా రైతు సంఘాన్ని సంప్రదించండి. ప్రభుత్వ సబ్సిడీ విత్తనాల గురించి అడగండి.",
                Language.TAMIL: "விதைகள் கிடைக்கவில்லை என்றால், உங்கள் அருகிலுள்ள வேளாண் மையம் அல்லது விவசாயிகள் சங்கத்தை தொடர்பு கொள்ளுங்கள். அரசு மானிய விதைகள் பற்றி விசாரியுங்கள்.",
                Language.ENGLISH: "If seeds are not available, contact your nearest agriculture center or farmer association. Ask about government subsidized seeds.",
            },
        },
        "ADV_FERT_001": {
            "category": AdvisoryCategory.FERTILIZER_AVAILABILITY,
            "duration_sec": 40,
            "content": {
                Language.KANNADA: "ರಸಗೊಬ್ಬರ ಸಿಗದಿದ್ದರೆ, ಸಾವಯವ ಗೊಬ್ಬರ ಬಳಸುವುದನ್ನು ಪರಿಗಣಿಸಿ. ಹಸಿರು ಎಲೆ ಗೊಬ್ಬರ ಮತ್ತು ಕಾಂಪೋಸ್ಟ್ ಉತ್ತಮ ಪರ್ಯಾಯಗಳು.",
                Language.HINDI: "अगर खाद उपलब्ध नहीं है, तो जैविक खाद का उपयोग करने पर विचार करें। हरी पत्ती खाद और कम्पोस्ट अच्छे विकल्प हैं।",
                Language.MARATHI: "जर खत उपलब्ध नसेल, तर सेंद्रिय खत वापरण्याचा विचार करा. हिरवळीचे खत आणि कंपोस्ट हे चांगले पर्याय आहेत.",
                Language.TELUGU: "ఎరువులు అందుబాటులో లేకపోతే, సేంద్రీయ ఎరువులు ఉపయోగించడం పరిగణించండి. ఆకుపచ్చ ఆకు ఎరువు మరియు కంపోస్ట్ మంచి ప్రత్యామ్నాయాలు.",
                Language.TAMIL: "உரம் கிடைக்கவில்லை என்றால், இயற்கை உரம் பயன்படுத்துவதை பரிசீலியுங்கள். பச்சை இலை உரம் மற்றும் மக்கு எரு நல்ல மாற்றுகள்.",
                Language.ENGLISH: "If fertilizer is not available, consider using organic manure. Green leaf manure and compost are good alternatives.",
            },
        },
        "ADV_WATER_001": {
            "category": AdvisoryCategory.WATER_MANAGEMENT,
            "duration_sec": 45,
            "content": {
                Language.KANNADA: "ಮಳೆಯಾಶ್ರಿತ ಬೇಸಾಯದಲ್ಲಿ, ನೀರಿನ ಸಂರಕ್ಷಣೆ ಮುಖ್ಯ. ಮಲ್ಚಿಂಗ್ ಮಾಡಿ ಮತ್ತು ಮಳೆ ನೀರು ಕೊಯ್ಲು ಪರಿಗಣಿಸಿ. ಬರ ನಿರೋಧಕ ಬೆಳೆ ತಳಿಗಳನ್ನು ಆಯ್ಕೆ ಮಾಡಿ.",
                Language.HINDI: "बारिश पर निर्भर खेती में पानी का संरक्षण महत्वपूर्ण है। मल्चिंग करें और वर्षा जल संचयन पर विचार करें। सूखा प्रतिरोधी फसल किस्मों का चयन करें।",
                Language.MARATHI: "पावसावर अवलंबून शेतीत पाण्याचे संवर्धन महत्त्वाचे आहे. मल्चिंग करा आणि पावसाचे पाणी साठवण्याचा विचार करा. दुष्काळ प्रतिरोधक पीक वाणांची निवड करा.",
                Language.TELUGU: "వర్షాధార వ్యవసాయంలో నీటి సంరక్షణ ముఖ్యం. మల్చింగ్ చేయండి మరియు వర్షపు నీటిని సేకరించడం పరిగణించండి. కరువు నిరోధక పంట రకాలను ఎంచుకోండి.",
                Language.TAMIL: "மழையை நம்பிய விவசாயத்தில் நீர் சேமிப்பு முக்கியம். மல்ச்சிங் செய்யுங்கள் மற்றும் மழைநீர் சேகரிப்பை பரிசீலியுங்கள். வறட்சி தாங்கும் பயிர் ரகங்களை தேர்வு செய்யுங்கள்.",
                Language.ENGLISH: "In rainfed farming, water conservation is important. Do mulching and consider rainwater harvesting. Select drought-resistant crop varieties.",
            },
        },
        "ADV_GENERAL_001": {
            "category": AdvisoryCategory.GENERAL,
            "duration_sec": 30,
            "content": {
                Language.KANNADA: "ಉತ್ತಮ ಬೆಳೆ ಯೋಜನೆಗಾಗಿ, ನಿಮ್ಮ ಸ್ಥಳೀಯ ಕೃಷಿ ಅಧಿಕಾರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ. ಹವಾಮಾನ ಮುನ್ಸೂಚನೆಯನ್ನು ನಿಯಮಿತವಾಗಿ ಪರಿಶೀಲಿಸಿ.",
                Language.HINDI: "बेहतर फसल योजना के लिए, अपने स्थानीय कृषि अधिकारी से संपर्क करें। मौसम पूर्वानुमान नियमित रूप से जांचें।",
                Language.MARATHI: "चांगल्या पीक नियोजनासाठी, तुमच्या स्थानिक कृषी अधिकाऱ्याशी संपर्क साधा. हवामान अंदाज नियमितपणे तपासा.",
                Language.TELUGU: "మెరుగైన పంట ప్రణాళిక కోసం, మీ స్థానిక వ్యవసాయ అధికారిని సంప్రదించండి. వాతావరణ సూచనను క్రమం తప్పకుండా తనిఖీ చేయండి.",
                Language.TAMIL: "சிறந்த பயிர் திட்டமிடலுக்கு, உங்கள் உள்ளூர் வேளாண் அதிகாரியை தொடர்பு கொள்ளுங்கள். வானிலை முன்னறிவிப்பை தொடர்ந்து சரிபார்க்கவும்.",
                Language.ENGLISH: "For better crop planning, contact your local agriculture officer. Check weather forecast regularly.",
            },
        },
    }

    def __init__(self):
        self.rules = self._build_rules()

    def _build_rules(self) -> list[AdvisoryRule]:
        """Build the rule set based on advisory_rules.md."""
        return [
            AdvisoryRule(
                rule_id="RULE_SEED",
                condition=lambda ctx: ctx.get("seed_available") is False,
                advisory_id="ADV_SEED_001",
                category=AdvisoryCategory.SEED_AVAILABILITY,
                priority=10,
            ),
            AdvisoryRule(
                rule_id="RULE_FERTILIZER",
                condition=lambda ctx: ctx.get("fertilizer_available") is False,
                advisory_id="ADV_FERT_001",
                category=AdvisoryCategory.FERTILIZER_AVAILABILITY,
                priority=9,
            ),
            AdvisoryRule(
                rule_id="RULE_WATER",
                condition=lambda ctx: ctx.get("irrigation_type") == "rainfed"
                or ctx.get("irrigation_adequate") is False,
                advisory_id="ADV_WATER_001",
                category=AdvisoryCategory.WATER_MANAGEMENT,
                priority=8,
            ),
            AdvisoryRule(
                rule_id="RULE_DEFAULT",
                condition=lambda ctx: True,  # Always matches as fallback
                advisory_id="ADV_GENERAL_001",
                category=AdvisoryCategory.GENERAL,
                priority=0,
            ),
        ]

    def select_advisory(
        self,
        context: dict[str, Any],
        language: Language = Language.HINDI,
    ) -> Advisory:
        """
        Select the most appropriate advisory based on context.

        Args:
            context: Farmer response context (crop, seed_available, etc.)
            language: Target language for advisory

        Returns:
            Advisory object with content in the specified language
        """
        logger.info("selecting_advisory", context=context, language=language.value)

        # Find matching rules sorted by priority
        matching_rules = [
            rule for rule in self.rules
            if rule.matches(context)
        ]
        matching_rules.sort(key=lambda r: r.priority, reverse=True)

        if not matching_rules:
            # Fallback to default
            advisory_id = "ADV_GENERAL_001"
        else:
            advisory_id = matching_rules[0].advisory_id

        # Get advisory content
        advisory_data = self.ADVISORY_CONTENT.get(advisory_id, self.ADVISORY_CONTENT["ADV_GENERAL_001"])
        content = advisory_data["content"].get(language, advisory_data["content"][Language.HINDI])

        logger.info(
            "advisory_selected",
            advisory_id=advisory_id,
            category=advisory_data["category"].value,
            language=language.value,
        )

        return Advisory(
            advisory_id=advisory_id,
            language=language,
            category=advisory_data["category"],
            text=content,
            duration_sec=advisory_data["duration_sec"],
        )

    def get_all_advisories(self, language: Language = Language.HINDI) -> list[Advisory]:
        """Get all available advisories in a language."""
        advisories = []
        for advisory_id, data in self.ADVISORY_CONTENT.items():
            content = data["content"].get(language, data["content"][Language.HINDI])
            advisories.append(
                Advisory(
                    advisory_id=advisory_id,
                    language=language,
                    category=data["category"],
                    text=content,
                    duration_sec=data["duration_sec"],
                )
            )
        return advisories


# Singleton instance
_advisory_engine: AdvisoryEngine | None = None


def get_advisory_engine() -> AdvisoryEngine:
    """Get the advisory engine singleton."""
    global _advisory_engine
    if _advisory_engine is None:
        _advisory_engine = AdvisoryEngine()
    return _advisory_engine
