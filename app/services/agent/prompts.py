"""
Prompt templates for the voice agent.
Multilingual prompts for each state and question.
"""

from app.models import AgentState, Language, AgentPrompt


class PromptManager:
    """
    Manages multilingual prompts for the voice agent.
    All prompts are designed to be short (30-45 seconds when spoken).
    """

    def __init__(self):
        self._prompts = self._load_prompts()

    def _load_prompts(self) -> dict:
        """Load all prompt templates."""
        return {
            "language_selection": {
                # Multilingual prompt for language selection
                "text": (
                    "Namaskara. Kannada ke liye 1 dabaiye. "
                    "Hindi ke liye 2 dabaiye. "
                    "Marathi ke liye 3 dabaiye. "
                    "Telugu ke liye 4 dabaiye. "
                    "Tamil ke liye 5 dabaiye. "
                    "English ke liye 6 dabaiye."
                ),
                "language": "multi",
            },
            "consent": {
                Language.KANNADA: "ನಿಮ್ಮ ಬೆಳೆ ಮಾಹಿತಿಯನ್ನು ಸಂಗ್ರಹಿಸಲು ನಿಮ್ಮ ಒಪ್ಪಿಗೆ ಬೇಕು. ಒಪ್ಪಿಗೆ ನೀಡಲು ಹೌದು ಎಂದು ಹೇಳಿ.",
                Language.HINDI: "आपकी फसल की जानकारी इकट्ठा करने के लिए आपकी सहमति चाहिए। सहमति देने के लिए हाँ बोलें।",
                Language.MARATHI: "तुमच्या पिकाची माहिती गोळा करण्यासाठी तुमची संमती आवश्यक आहे. संमती देण्यासाठी हो म्हणा.",
                Language.TELUGU: "మీ పంట సమాచారాన్ని సేకరించడానికి మీ అనుమతి అవసరం. అనుమతి ఇవ్వడానికి అవును అని చెప్పండి.",
                Language.TAMIL: "உங்கள் பயிர் தகவலை சேகரிக்க உங்கள் ஒப்புதல் தேவை. ஒப்புதல் அளிக்க ஆம் என்று சொல்லுங்கள்.",
                Language.ENGLISH: "We need your consent to collect crop information. Please say yes to give consent.",
            },
            "profile_questions": {
                "district": {
                    Language.KANNADA: "ನೀವು ಯಾವ ಜಿಲ್ಲೆಯಲ್ಲಿದ್ದೀರಿ?",
                    Language.HINDI: "आप किस जिले में हैं?",
                    Language.MARATHI: "तुम्ही कोणत्या जिल्ह्यात आहात?",
                    Language.TELUGU: "మీరు ఏ జిల్లాలో ఉన్నారు?",
                    Language.TAMIL: "நீங்கள் எந்த மாவட்டத்தில் இருக்கிறீர்கள்?",
                    Language.ENGLISH: "Which district are you in?",
                },
                "landholding": {
                    Language.KANNADA: "ನಿಮ್ಮ ಹೊಲದ ಗಾತ್ರ ಎಷ್ಟು? ಒಂದು ಎಕರೆಗಿಂತ ಕಡಿಮೆ ಅಥವಾ ಹೆಚ್ಚು?",
                    Language.HINDI: "आपके खेत का आकार कितना है? एक एकड़ से कम या ज्यादा?",
                    Language.MARATHI: "तुमच्या शेताचा आकार किती आहे? एक एकर पेक्षा कमी की जास्त?",
                    Language.TELUGU: "మీ పొలం పరిమాణం ఎంత? ఒక ఎకరం కంటే తక్కువా లేదా ఎక్కువా?",
                    Language.TAMIL: "உங்கள் நிலத்தின் அளவு என்ன? ஒரு ஏக்கருக்கும் குறைவா அல்லது அதிகமா?",
                    Language.ENGLISH: "What is your land size? Less than one acre or more?",
                },
                "irrigation_type": {
                    Language.KANNADA: "ನಿಮ್ಮ ನೀರಾವರಿ ಯಾವುದು? ಮಳೆಯಾಶ್ರಿತ, ಬೋರ್‌ವೆಲ್, ಅಥವಾ ಕಾಲುವೆ?",
                    Language.HINDI: "आपकी सिंचाई कैसी है? बारिश पर निर्भर, बोरवेल, या नहर?",
                    Language.MARATHI: "तुमची सिंचाई कशी आहे? पावसावर अवलंबून, बोरवेल, किंवा कालवा?",
                    Language.TELUGU: "మీ నీటిపారుదల ఏమిటి? వర్షాధారం, బోర్‌వెల్, లేదా కాలువ?",
                    Language.TAMIL: "உங்கள் நீர்ப்பாசனம் என்ன? மழையை நம்பியது, போர்வெல், அல்லது கால்வாய்?",
                    Language.ENGLISH: "What is your irrigation type? Rainfed, borewell, or canal?",
                },
            },
            "readiness_questions": {
                "crop_planned": {
                    Language.KANNADA: "ಈ ಋತುವಿನಲ್ಲಿ ನೀವು ಯಾವ ಬೆಳೆ ಬೆಳೆಯಲು ಯೋಜಿಸಿದ್ದೀರಿ?",
                    Language.HINDI: "इस सीजन में आप कौन सी फसल उगाने की योजना बना रहे हैं?",
                    Language.MARATHI: "या हंगामात तुम्ही कोणते पीक घेण्याचा विचार करत आहात?",
                    Language.TELUGU: "ఈ సీజన్‌లో మీరు ఏ పంట పండించాలని ప్లాన్ చేస్తున్నారు?",
                    Language.TAMIL: "இந்த சீசனில் நீங்கள் என்ன பயிர் செய்ய திட்டமிட்டுள்ளீர்கள்?",
                    Language.ENGLISH: "What crop are you planning to grow this season?",
                },
                "seed_available": {
                    Language.KANNADA: "ನಿಮ್ಮ ಬಿತ್ತನೆ ಬೀಜ ಸಿದ್ಧವಾಗಿದೆಯೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ?",
                    Language.HINDI: "क्या आपके पास बीज तैयार है? हाँ या नहीं?",
                    Language.MARATHI: "तुमचे बियाणे तयार आहे का? हो किंवा नाही?",
                    Language.TELUGU: "మీ విత్తనాలు సిద్ధంగా ఉన్నాయా? అవును లేదా కాదు?",
                    Language.TAMIL: "உங்கள் விதைகள் தயாரா? ஆம் அல்லது இல்லை?",
                    Language.ENGLISH: "Do you have seeds ready? Yes or no?",
                },
                "fertilizer_available": {
                    Language.KANNADA: "ನಿಮಗೆ ಗೊಬ್ಬರ ಸಿಗುತ್ತಿದೆಯೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ?",
                    Language.HINDI: "क्या आपको खाद मिल रही है? हाँ या नहीं?",
                    Language.MARATHI: "तुम्हाला खत मिळत आहे का? हो किंवा नाही?",
                    Language.TELUGU: "మీకు ఎరువులు దొరుకుతున్నాయా? అవును లేదా కాదు?",
                    Language.TAMIL: "உங்களுக்கு உரம் கிடைக்கிறதா? ஆம் அல்லது இல்லை?",
                    Language.ENGLISH: "Is fertilizer available to you? Yes or no?",
                },
                "irrigation_adequate": {
                    Language.KANNADA: "ನೀರಾವರಿ ಸಾಕಷ್ಟು ಇದೆಯೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ?",
                    Language.HINDI: "क्या सिंचाई की व्यवस्था पर्याप्त है? हाँ या नहीं?",
                    Language.MARATHI: "सिंचाईची व्यवस्था पुरेशी आहे का? हो किंवा नाही?",
                    Language.TELUGU: "నీటిపారుదల సరిపోతుందా? అవును లేదా కాదు?",
                    Language.TAMIL: "நீர்ப்பாசனம் போதுமானதா? ஆம் அல்லது இல்லை?",
                    Language.ENGLISH: "Is irrigation adequate? Yes or no?",
                },
                "primary_concern": {
                    Language.KANNADA: "ಈ ಋತುವಿನಲ್ಲಿ ನಿಮ್ಮ ಮುಖ್ಯ ಕಾಳಜಿ ಏನು?",
                    Language.HINDI: "इस सीजन में आपकी मुख्य चिंता क्या है?",
                    Language.MARATHI: "या हंगामात तुमची मुख्य चिंता काय आहे?",
                    Language.TELUGU: "ఈ సీజన్‌లో మీ ప్రధాన ఆందోళన ఏమిటి?",
                    Language.TAMIL: "இந்த சீசனில் உங்கள் முக்கிய கவலை என்ன?",
                    Language.ENGLISH: "What is your main concern this season?",
                },
            },
            "advisory_intro": {
                Language.KANNADA: "ನಿಮ್ಮ ಮಾಹಿತಿಯ ಆಧಾರದ ಮೇಲೆ, ಇಲ್ಲಿ ಒಂದು ಸಲಹೆ ಇದೆ.",
                Language.HINDI: "आपकी जानकारी के आधार पर, यहाँ एक सलाह है।",
                Language.MARATHI: "तुमच्या माहितीच्या आधारे, येथे एक सल्ला आहे.",
                Language.TELUGU: "మీ సమాచారం ఆధారంగా, ఇక్కడ ఒక సలహా ఉంది.",
                Language.TAMIL: "உங்கள் தகவலின் அடிப்படையில், இங்கே ஒரு ஆலோசனை உள்ளது.",
                Language.ENGLISH: "Based on your information, here is an advisory.",
            },
            "follow_up": {
                Language.KANNADA: "WhatsApp ಅಥವಾ Telegram ನಲ್ಲಿ ಹೆಚ್ಚಿನ ಮಾಹಿತಿ ಬೇಕೇ? ಹೌದು ಅಥವಾ ಇಲ್ಲ?",
                Language.HINDI: "क्या आप WhatsApp या Telegram पर और जानकारी चाहते हैं? हाँ या नहीं?",
                Language.MARATHI: "WhatsApp किंवा Telegram वर अधिक माहिती हवी आहे का? हो किंवा नाही?",
                Language.TELUGU: "WhatsApp లేదా Telegram లో మరింత సమాచారం కావాలా? అవును లేదా కాదు?",
                Language.TAMIL: "WhatsApp அல்லது Telegram இல் கூடுதல் தகவல் வேண்டுமா? ஆம் அல்லது இல்லை?",
                Language.ENGLISH: "Would you like more information on WhatsApp or Telegram? Yes or no?",
            },
            "end": {
                Language.KANNADA: "ಧನ್ಯವಾದಗಳು. ನಿಮ್ಮ ಕರೆಗೆ ಕೃತಜ್ಞತೆಗಳು. ಶುಭ ಬೆಳೆಗಾಗಿ ಶುಭ ಹಾರೈಕೆಗಳು.",
                Language.HINDI: "धन्यवाद। आपकी कॉल के लिए आभार। अच्छी फसल के लिए शुभकामनाएं।",
                Language.MARATHI: "धन्यवाद। तुमच्या कॉलसाठी आभार। चांगल्या पिकासाठी शुभेच्छा.",
                Language.TELUGU: "ధన్యవాదాలు. మీ కాల్‌కు కృతజ్ఞతలు. మంచి పంట కోసం శుభాకాంక్షలు.",
                Language.TAMIL: "நன்றி. உங்கள் அழைப்புக்கு நன்றி. நல்ல பயிருக்கு வாழ்த்துக்கள்.",
                Language.ENGLISH: "Thank you. Thanks for your call. Best wishes for a good harvest.",
            },
            "retry": {
                Language.KANNADA: "ಕ್ಷಮಿಸಿ, ನನಗೆ ಅರ್ಥವಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಹೇಳಿ.",
                Language.HINDI: "माफ़ कीजिए, मुझे समझ नहीं आया। कृपया फिर से बोलें।",
                Language.MARATHI: "माफ करा, मला समजले नाही. कृपया पुन्हा सांगा.",
                Language.TELUGU: "క్షమించండి, నాకు అర్థం కాలేదు. దయచేసి మళ్ళీ చెప్పండి.",
                Language.TAMIL: "மன்னிக்கவும், எனக்கு புரியவில்லை. தயவுசெய்து மீண்டும் சொல்லுங்கள்.",
                Language.ENGLISH: "Sorry, I didn't understand. Please say that again.",
            },
            "consent_denied_end": {
                Language.KANNADA: "ಧನ್ಯವಾದಗಳು. ನಿಮ್ಮ ಆಯ್ಕೆಯನ್ನು ಗೌರವಿಸುತ್ತೇವೆ. ನಮಸ್ಕಾರ.",
                Language.HINDI: "धन्यवाद। हम आपकी पसंद का सम्मान करते हैं। नमस्कार।",
                Language.MARATHI: "धन्यवाद। आम्ही तुमच्या निवडीचा आदर करतो. नमस्कार.",
                Language.TELUGU: "ధన్యవాదాలు. మేము మీ ఎంపికను గౌరవిస్తాము. నమస్కారం.",
                Language.TAMIL: "நன்றி. உங்கள் தேர்வை மதிக்கிறோம். வணக்கம்.",
                Language.ENGLISH: "Thank you. We respect your choice. Goodbye.",
            },
        }

    def get_language_selection_prompt(self) -> AgentPrompt:
        """Get the multilingual language selection prompt."""
        data = self._prompts["language_selection"]
        return AgentPrompt(text=data["text"], language=data["language"])

    def get_consent_prompt(self, language: Language) -> AgentPrompt:
        """Get consent prompt in specified language."""
        text = self._prompts["consent"].get(language, self._prompts["consent"][Language.HINDI])
        return AgentPrompt(text=text, language=language.value)

    def get_profile_question_prompt(self, question_key: str, language: Language) -> AgentPrompt:
        """Get profile question prompt."""
        questions = self._prompts["profile_questions"]
        if question_key in questions:
            text = questions[question_key].get(language, questions[question_key][Language.HINDI])
        else:
            text = "Please provide the information."
        return AgentPrompt(text=text, language=language.value)

    def get_readiness_question_prompt(self, question_key: str, language: Language) -> AgentPrompt:
        """Get crop readiness question prompt."""
        questions = self._prompts["readiness_questions"]
        if question_key in questions:
            text = questions[question_key].get(language, questions[question_key][Language.HINDI])
        else:
            text = "Please answer the question."
        return AgentPrompt(text=text, language=language.value)

    def get_advisory_intro_prompt(self, language: Language) -> AgentPrompt:
        """Get advisory introduction prompt."""
        text = self._prompts["advisory_intro"].get(
            language, self._prompts["advisory_intro"][Language.HINDI]
        )
        return AgentPrompt(text=text, language=language.value)

    def get_follow_up_prompt(self, language: Language) -> AgentPrompt:
        """Get follow-up offer prompt."""
        text = self._prompts["follow_up"].get(language, self._prompts["follow_up"][Language.HINDI])
        return AgentPrompt(text=text, language=language.value)

    def get_end_prompt(self, language: Language) -> AgentPrompt:
        """Get call end prompt."""
        text = self._prompts["end"].get(language, self._prompts["end"][Language.HINDI])
        return AgentPrompt(text=text, language=language.value)

    def get_retry_prompt(self, state: AgentState, language: Language) -> AgentPrompt:
        """Get retry prompt for unclear input."""
        text = self._prompts["retry"].get(language, self._prompts["retry"][Language.HINDI])
        return AgentPrompt(text=text, language=language.value)

    def get_consent_denied_prompt(self, language: Language) -> AgentPrompt:
        """Get consent denied end prompt."""
        text = self._prompts["consent_denied_end"].get(
            language, self._prompts["consent_denied_end"][Language.HINDI]
        )
        return AgentPrompt(text=text, language=language.value)
