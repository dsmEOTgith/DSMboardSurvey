import streamlit as st
import sqlite3
import pandas as pd
from collections import Counter
import re
from datetime import datetime
from pathlib import Path

st.set_page_config(
    page_title="DSM Church Member Survey",
    page_icon="⛪",
    layout="wide",
)

# -----------------------------
# Global styling — DSM high-contrast light interface
# Clearly visible radio choices, dropdowns, entry fields, and focus rings.
# -----------------------------
st.markdown(
    """
    <style>
    :root {
        --dsm-ink: #14263B;
        --dsm-accent: #075A9E;
        --dsm-border: #61758E;
        --dsm-surface: #FFFFFF;
        --dsm-select: #E6F2FF;
    }

    /* Clear, readable typography throughout all three app pages. */
    html, body, [class*="css"], .stApp {
        font-size: 18px;
    }
    .stApp, [data-testid="stAppViewContainer"] {
        background-color: #F6F9FD !important;
        color: var(--dsm-ink) !important;
    }
    [data-testid="stSidebar"] {
        background-color: #EAF1F9 !important;
    }
    .stMarkdown, .stText, .stCaption, .stAlert, .stRadio, .stSelectbox,
    .stMultiSelect, .stTextInput, .stTextArea, .stCheckbox, .stButton,
    [data-testid="stWidgetLabel"] p, [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] label {
        font-size: 18px !important;
        line-height: 1.55 !important;
    }
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label,
    label[data-testid="stWidgetLabel"] {
        color: var(--dsm-ink) !important;
        font-weight: 650 !important;
    }
    h1 { font-size: 2.25rem !important; color: #133455 !important; }
    h2 { font-size: 1.85rem !important; color: #133455 !important; }
    h3 { font-size: 1.45rem !important; color: #133455 !important; }
    [data-testid="stMetricLabel"] { font-size: 17px !important; }
    [data-testid="stMetricValue"] { font-size: 2rem !important; }
    button p { font-size: 18px !important; }
    [data-testid="stDataFrame"] { font-size: 17px !important; }

    /* Radio selections: each response has a distinct bordered card.
       :has(input:checked) highlights the chosen response in blue. */
    [data-testid="stRadio"] [role="radiogroup"] > label {
        background: var(--dsm-surface) !important;
        border: 2px solid #8397AC !important;
        border-radius: 10px !important;
        padding: 8px 12px !important;
        margin: 4px 5px 5px 0 !important;
        min-height: 46px !important;
        box-shadow: 0 1px 3px rgba(16, 40, 65, 0.10) !important;
        transition: background-color .12s, border-color .12s, box-shadow .12s;
    }
    [data-testid="stRadio"] [role="radiogroup"] > label:hover {
        border-color: #17649F !important;
        background: #F0F7FF !important;
    }
    [data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked),
    [data-testid="stRadio"] [role="radiogroup"] > label:has([aria-checked="true"]) {
        background: var(--dsm-select) !important;
        border-color: #075A9E !important;
        box-shadow: inset 0 0 0 1px #075A9E, 0 2px 5px rgba(7,90,158,.12) !important;
    }
    [data-testid="stRadio"] [role="radiogroup"] > label p,
    [data-testid="stRadio"] [role="radiogroup"] > label span {
        color: var(--dsm-ink) !important;
        font-size: 17px !important;
        font-weight: 550 !important;
    }
    [data-testid="stRadio"] input[type="radio"] {
        accent-color: var(--dsm-accent) !important;
        width: 19px !important;
        height: 19px !important;
    }

    /* Dropdown and multi-select controls. */
    [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stMultiSelect"] [data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        color: var(--dsm-ink) !important;
        border: 2px solid var(--dsm-border) !important;
        border-radius: 10px !important;
        min-height: 52px !important;
        box-shadow: 0 1px 4px rgba(16,40,65,.12) !important;
    }
    [data-testid="stSelectbox"] [data-baseweb="select"]:focus-within > div,
    [data-testid="stMultiSelect"] [data-baseweb="select"]:focus-within > div {
        border-color: var(--dsm-accent) !important;
        box-shadow: 0 0 0 3px rgba(7,90,158,.20) !important;
    }
    [data-testid="stSelectbox"] [data-baseweb="select"] *,
    [data-testid="stMultiSelect"] [data-baseweb="select"] * {
        color: var(--dsm-ink) !important;
        font-size: 17px !important;
    }
    [data-baseweb="popover"] [role="listbox"] {
        background-color: #FFFFFF !important;
        border: 2px solid var(--dsm-border) !important;
        border-radius: 10px !important;
        box-shadow: 0 6px 20px rgba(16,40,65,.18) !important;
    }
    [data-baseweb="popover"] [role="option"] {
        color: var(--dsm-ink) !important;
        font-size: 17px !important;
        min-height: 41px !important;
    }
    [data-baseweb="popover"] [role="option"]:hover {
        background: #E6F2FF !important;
    }

    /* Single-line and multiline text entry, including admin login. */
    [data-testid="stTextInput"] [data-baseweb="input"],
    [data-testid="stTextArea"] [data-baseweb="textarea"] {
        background: #FFFFFF !important;
        border: 2px solid var(--dsm-border) !important;
        border-radius: 10px !important;
        box-shadow: 0 1px 4px rgba(16,40,65,.12) !important;
    }
    [data-testid="stTextInput"] [data-baseweb="input"]:focus-within,
    [data-testid="stTextArea"] [data-baseweb="textarea"]:focus-within {
        border-color: var(--dsm-accent) !important;
        box-shadow: 0 0 0 3px rgba(7,90,158,.20) !important;
    }
    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea {
        color: var(--dsm-ink) !important;
        -webkit-text-fill-color: var(--dsm-ink) !important;
        background: #FFFFFF !important;
        font-size: 18px !important;
        line-height: 1.5 !important;
        caret-color: #075A9E !important;
    }
    [data-testid="stTextInput"] input {
        min-height: 49px !important;
    }
    [data-testid="stTextArea"] textarea {
        min-height: 100px !important;
    }
    [data-testid="stTextInput"] input::placeholder,
    [data-testid="stTextArea"] textarea::placeholder {
        color: #61758E !important;
        -webkit-text-fill-color: #61758E !important;
        opacity: 1 !important;
    }

    /* The confirmation checkbox is visible even on very white screens. */
    [data-testid="stCheckbox"] label {
        background: #FFFFFF !important;
        border: 2px solid #8397AC !important;
        border-radius: 10px !important;
        padding: 9px 13px !important;
    }
    [data-testid="stCheckbox"] input[type="checkbox"] {
        accent-color: var(--dsm-accent) !important;
    }

    /* Clear expander borders help group committee questions. */
    [data-testid="stExpander"] details {
        background: #FFFFFF !important;
        border: 1.5px solid #879BAF !important;
        border-radius: 11px !important;
        margin-bottom: 8px !important;
    }
    [data-testid="stExpander"] summary p {
        font-size: 19px !important;
        font-weight: 700 !important;
        color: #133455 !important;
    }
    [data-testid="stForm"] {
        border: 1.5px solid #B7C7D7 !important;
        border-radius: 12px !important;
        background: #FAFCFF !important;
    }
    [data-testid="stButton"] button,
    [data-testid="stFormSubmitButton"] button,
    [data-testid="stDownloadButton"] button {
        border: 2px solid #0B5C9E !important;
        border-radius: 10px !important;
        min-height: 46px !important;
        font-weight: 700 !important;
    }
    [data-testid="stButton"] button:focus-visible,
    [data-testid="stFormSubmitButton"] button:focus-visible,
    [data-testid="stDownloadButton"] button:focus-visible {
        outline: 3px solid #145FA5 !important;
        outline-offset: 3px !important;
    }

    /* More visible focus indicator for keyboard and accessibility users. */
    [data-testid="stRadio"] label:focus-within,
    [data-testid="stCheckbox"] label:focus-within {
        outline: 3px solid rgba(7,90,158,.42) !important;
        outline-offset: 2px !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

DB_PATH = Path(__file__).resolve().parent / "church_survey.db"

# Canonical English section names and questions are used for storage and analytics.
# The member-facing Amharic survey displays translated labels while saving the same canonical keys.
SECTIONS = {
    "Board / Executive Committee": [
        "The Board/Executive Committee provides effective, fair, transparent, and accountable leadership, communicates important matters clearly, and considers the concerns and best interests of the congregation."
    ],
    "Treasurer & Accounting": [
        "Church finances are accurately and responsibly managed, with appropriate financial reporting, transparency, accountability, and proper use of Church funds."
    ],
    "Fundraising & Benefits": [
        "Fundraising activities are well organized, clearly communicated, transparently managed, and effectively support the Church's programs, projects, and financial needs."
    ],
    "Membership Committee": [
        "The Membership Committee effectively welcomes and supports members, maintains accurate records, responds to member concerns, communicates well, and encourages active participation in Church life."
    ],
    "Education Committee": [
        "The Education Committee provides well-organized and effective Orthodox Christian education for children, youth, and adults and communicates educational programs appropriately to members and parents."
    ],
    "Property Management": [
        "Church buildings, property, and equipment are kept clean, safe, properly maintained, and responsibly managed, with repairs and improvement projects addressed appropriately and on time."
    ],
    "Social Committee": [
        "The Social Committee organizes welcoming and well-communicated activities that promote fellowship, unity, member participation, and support within the Church community."
    ],
    "Auditing Committee": [
        "The Auditing Committee independently and objectively reviews Church financial records and procedures and appropriately communicates findings, recommendations, and follow-up actions."
    ],
    "Election Committee": [
        "The Election Committee clearly communicates election rules and conducts nominations, voting, vote counting, and reporting of results fairly, independently, transparently, and with integrity."
    ],
    "New Church Building Committee": [
        "The New Church Building Committee effectively manages construction progress, provides regular updates to the congregation, maintains financial transparency, manages permits and approvals, explains significant design changes, and responsibly handles contracts and related project matters."
    ],
    "Audio Visual and Website Committee": [
        "The Audio Visual and Website Committee effectively manages and maintains the church's sound system, televisions, projectors, worship-service presentations, and website, providing reliable technical support and accurate, up-to-date online information."
    ],
    "Overall Church Administration": [
        "Overall, Church leadership and committees work together effectively, transparently, and responsibly to serve the spiritual, administrative, financial, and community needs of the congregation."
    ],
}

SURVEY_VERSION = "condensed_v4"
LEGACY_VERSION = "legacy_detailed"

AM_SECTION_NAMES = {
    "Board / Executive Committee": "ቦርድ / ሥራ አስፈጻሚ ኮሚቴ",
    "Treasurer & Accounting": "ገንዘብ ያዥና ሂሳብ ክፍል",
    "Fundraising & Benefits": "ገቢ ማሰባሰብና ጥቅማጥቅም ኮሚቴ",
    "Membership Committee": "አባልነት ኮሚቴ",
    "Education Committee": "ትምህርት ኮሚቴ",
    "Property Management": "ንብረት አስተዳደር",
    "Social Committee": "ማኅበራዊ ጉዳይ ኮሚቴ",
    "Auditing Committee": "ኦዲት ኮሚቴ",
    "Election Committee": "ምርጫ ኮሚቴ",
    "New Church Building Committee": "የአዲሱ ቤተ ክርስቲያን ግንባታ ኮሚቴ",
    "Audio Visual and Website Committee": "የድምፅ፣ የምስልና የድረ ገጽ ኮሚቴ",
    "Overall Church Administration": "አጠቃላይ የቤተ ክርስቲያን አስተዳደር",
}

AM_QUESTIONS = {
    "Board / Executive Committee":
        "ቦርድ / ሥራ አስፈጻሚ ኮሚቴው ውጤታማ፣ ፍትሐዊ፣ ግልጽና ተጠያቂነት ያለው አመራር ይሰጣል፤ አስፈላጊ ጉዳዮችን በግልጽ ያሳውቃል፣ የምዕመናኑን ጥያቄዎችና ጥቅሞችም ያገናዝባል።",
    "Treasurer & Accounting":
        "የቤተ ክርስቲያኑ ገንዘብ በትክክልና በኃላፊነት ይተዳደራል፤ ተገቢ የፋይናንስ ሪፖርት፣ ግልጽነት፣ ተጠያቂነትና የገንዘብ አጠቃቀም ይጠበቃሉ።",
    "Fundraising & Benefits":
        "የገቢ ማሰባሰብ ተግባራት በአግባቡ ይደራጃሉ፣ በግልጽ ይገለጻሉ፣ በተጠያቂነት ይመራሉ፤ የቤተ ክርስቲያኑን ፕሮግራሞች፣ ፕሮጀክቶችና የገንዘብ ፍላጎቶች በውጤታማነት ይደግፋሉ።",
    "Membership Committee":
        "የአባልነት ኮሚቴው አባላትን በአግባቡ ይቀበላልና ይደግፋል፣ ትክክለኛ መዝገቦችን ይይዛል፣ ለአባላት ጥያቄዎች ምላሽ ይሰጣል፣ ጥሩ ግንኙነት ያደርጋል እና በቤተ ክርስቲያን ተግባራት ተሳትፎን ያበረታታል።",
    "Education Committee":
        "የትምህርት ኮሚቴው ለሕፃናት፣ ለወጣቶችና ለአዋቂዎች በአግባቡ የተደራጀና ውጤታማ የኦርቶዶክስ ክርስትና ትምህርት ያቀርባል፤ የትምህርት ፕሮግራሞችንም ለአባላትና ለወላጆች በአግባቡ ያሳውቃል።",
    "Property Management":
        "የቤተ ክርስቲያኑ ሕንፃዎች፣ ንብረቶችና መሣሪያዎች ንጹሕ፣ ደህንነታቸው የተጠበቀና በአግባቡ የተንከባከቡ ናቸው፤ ጥገናዎችና የማሻሻያ ፕሮጀክቶችም በኃላፊነትና በወቅቱ ይከናወናሉ።",
    "Social Committee":
        "የማኅበራዊ ጉዳይ ኮሚቴው ሁሉን የሚያካትቱና በግልጽ የሚታወቁ ዝግጅቶችን በማዘጋጀት ኅብረትን፣ አንድነትን፣ የአባላትን ተሳትፎና በማኅበረሰቡ ውስጥ ያለውን ድጋፍ ያጠናክራል።",
    "Auditing Committee":
        "የኦዲት ኮሚቴው የቤተ ክርስቲያኑን የፋይናንስ መዝገቦችና አሠራሮች በነፃነትና በገለልተኝነት ይገመግማል፤ ውጤቶችን፣ ምክረ ሐሳቦችንና የክትትል እርምጃዎችንም በአግባቡ ያሳውቃል።",
    "Election Committee":
        "የምርጫ ኮሚቴው የምርጫ ደንቦችን በግልጽ ያሳውቃል፤ እጩዎችን ማቅረብ፣ ድምፅ መስጠትን፣ መቁጠርንና ውጤትን ማሳወቅን በፍትሐዊነት፣ በነፃነት፣ በግልጽነትና በታማኝነት ያካሂዳል።",
    "New Church Building Committee":
        "የአዲሱ ቤተ ክርስቲያን ግንባታ ኮሚቴ የግንባታውን ሂደት በውጤታማነት ይመራል፣ ለምዕመናን መደበኛ መረጃ ይሰጣል፣ የፋይናንስ ግልጽነትን ይጠብቃል፣ ፈቃዶችንና ማጽደቆችን ያስተናግዳል፣ አስፈላጊ የዲዛይን ለውጦችን ያብራራል፣ ውሎችንና ተያያዥ ጉዳዮችንም በኃላፊነት ያስተዳድራል።",
    "Audio Visual and Website Committee":
        "የድምፅ፣ የምስልና የድረ ገጽ ኮሚቴ የቤተ ክርስቲያኑን የድምፅ ሥርዓት፣ ቴሌቪዥኖች፣ ፕሮጀክተሮች፣ በአገልግሎት ጊዜ የሚቀርቡ ማቅረቢያዎችን እና ድረ ገጹን በአግባቡ ያስተዳድራልና ይንከባከባል፤ በወቅቱ የቴክኒክ ድጋፍ እና ትክክለኛና ወቅታዊ የድረ ገጽ መረጃ ያቀርባል።",
    "Overall Church Administration":
        "በአጠቃላይ የቤተ ክርስቲያኑ አመራርና ኮሚቴዎች የምዕመናኑን መንፈሳዊ፣ አስተዳደራዊ፣ የፋይናንስና ማኅበራዊ ፍላጎቶች ለማሟላት በውጤታማነት፣ በግልጽነትና በኃላፊነት ተባብረው ይሠራሉ።",
}

PRIORITIES = [
    "Spiritual ministry",
    "Children and youth education",
    "Adult religious education",
    "Membership engagement",
    "Communication with members",
    "Financial transparency",
    "Fundraising",
    "Church property improvement",
    "Social and fellowship activities",
    "Community outreach",
    "Support for elderly and members in need",
    "Youth and young-adult programs",
    "Other",
]

AM_PRIORITIES = {
    "Spiritual ministry": "መንፈሳዊ አገልግሎት",
    "Children and youth education": "የሕፃናትና የወጣቶች ትምህርት",
    "Adult religious education": "የአዋቂዎች የሃይማኖት ትምህርት",
    "Membership engagement": "የአባላት ተሳትፎ",
    "Communication with members": "ከአባላት ጋር ግንኙነት",
    "Financial transparency": "የፋይናንስ ግልጽነት",
    "Fundraising": "ገቢ ማሰባሰብ",
    "Church property improvement": "የቤተ ክርስቲያን ንብረት ማሻሻያ",
    "Social and fellowship activities": "ማኅበራዊና የኅብረት ተግባራት",
    "Community outreach": "የማኅበረሰብ አገልግሎት",
    "Support for elderly and members in need": "ለአረጋውያንና ድጋፍ ለሚፈልጉ አባላት እርዳታ",
    "Youth and young-adult programs": "የወጣቶችና የወጣት አዋቂዎች ፕሮግራሞች",
    "Other": "ሌላ",
}

RATING_KEYS = [5, 4, 3, 2, 1, None]
RATING_LABELS_EN = {
    5: "5 - Strongly Agree",
    4: "4 - Agree",
    3: "3 - Neutral / Not Sure",
    2: "2 - Disagree",
    1: "1 - Strongly Disagree",
    None: "N/A - Not Enough Information",
}
RATING_LABELS_AM = {
    5: "5 - በጣም እስማማለሁ",
    4: "4 - እስማማለሁ",
    3: "3 - ገለልተኛ / እርግጠኛ አይደለሁም",
    2: "2 - አልስማማም",
    1: "1 - በጣም አልስማማም",
    None: "N/A - ለመገምገም በቂ መረጃ የለኝም",
}

TENURE_OPTIONS = [
    "Prefer not to say", "Less than 1 year", "1–5 years", "6–10 years",
    "11–20 years", "More than 20 years"
]
TENURE_AM = {
    "Prefer not to say": "መግለጽ አልፈልግም",
    "Less than 1 year": "ከ1 ዓመት በታች",
    "1–5 years": "1–5 ዓመት",
    "6–10 years": "6–10 ዓመት",
    "11–20 years": "11–20 ዓመት",
    "More than 20 years": "ከ20 ዓመት በላይ",
}

FREQUENCY_OPTIONS = [
    "Prefer not to say", "Weekly", "Several times per month", "Monthly", "Occasionally", "Rarely"
]
FREQUENCY_AM = {
    "Prefer not to say": "መግለጽ አልፈልግም",
    "Weekly": "በየሳምንቱ",
    "Several times per month": "በወር ብዙ ጊዜ",
    "Monthly": "በየወሩ",
    "Occasionally": "አልፎ አልፎ",
    "Rarely": "አልፎ አልፎ ብቻ",
}

SERVED_OPTIONS = ["Prefer not to say", "Yes", "No"]
SERVED_AM = {
    "Prefer not to say": "መግለጽ አልፈልግም",
    "Yes": "አዎ",
    "No": "አይ",
}

STOPWORDS = {
    "the","and","for","that","with","this","from","are","our","church","members","member",
    "have","has","was","were","but","not","can","should","would","could","about","into",
    "their","there","they","them","you","your","all","more","need","needs","very","also",
    "please","because","been","being","when","where","what","which","who","how","than",
    "too","its","it's","use","used","make","made","get","good","better","improve","improvement",
    "እና","የ","ነው","ናቸው","ላይ","በ","ለ","ከ","ይህ","ይሆናል","ቤተ","ክርስቲያን","አባላት"
}

SURVEY_UI = {
    "English": {
        "church_name": "⛪ Houston Debre Selam Medhane Alem EOT Church",
        "title": "Church Member Questionnaire Survey",
        "language_label": "Survey language / የመጠይቁ ቋንቋ",
        "intro": "This survey is anonymous. Please answer honestly. For any question you do not know enough about, choose N/A.",
        "background": "Optional background information",
        "tenure_q": "How long have you been a member?",
        "frequency_q": "How often do you participate in Church services or activities?",
        "served_q": "Have you served on a Church committee or leadership position?",
        "ratings_title": "Committee and leadership ratings",
        "ratings_caption": "5 = Strongly Agree • 4 = Agree • 3 = Neutral/Not Sure • 2 = Disagree • 1 = Strongly Disagree • N/A = Not Enough Information",
        "priorities_title": "Member priorities",
        "priorities_q": "Which THREE areas should receive the greatest attention?",
        "priorities_help": "Select up to three.",
        "other_priority": "Please specify the other priority",
        "feedback_title": "Member feedback",
        "section_feedback": "Optional feedback or explanation",
        "section_placeholder": "Explain your rating or share a suggestion (optional).",
        "doing_well": "What is our Church doing well?",
        "needs_improvement": "What area needs the most improvement?",
        "leadership_suggestions": "What suggestions do you have for Church leadership or committees?",
        "general_feedback": "General comments, suggestions, concerns, or feedback",
        "consent": "I am ready to submit this anonymous survey.",
        "submit": "Submit Survey",
        "consent_warning": "Please check the confirmation box before submitting.",
        "success": "Thank you. Your anonymous response was submitted successfully.",
    },
    "አማርኛ": {
        "church_name": "⛪ ሂዩስተን ደብረ ሰላም መድኃኔ ዓለም የኢትዮጵያ ኦርቶዶክስ ተዋሕዶ ቤተ ክርስቲያን",
        "title": "የቤተ ክርስቲያን አባላት መጠይቅ",
        "language_label": "Survey language / የመጠይቁ ቋንቋ",
        "intro": "ይህ መጠይቅ ስም ሳይጠይቅ የሚሰበሰብ ሲሆን መልሶችዎ በሚስጥር ይጠበቃሉ። እባክዎ በቅንነት ይመልሱ። ስለ አንድ ጥያቄ በቂ መረጃ ከሌለዎት N/A ይምረጡ።",
        "background": "አማራጭ አጠቃላይ መረጃ",
        "tenure_q": "ለምን ያህል ጊዜ የቤተ ክርስቲያኑ አባል ሆነዋል?",
        "frequency_q": "በቤተ ክርስቲያኑ አገልግሎት ወይም ተግባራት ምን ያህል ጊዜ ይሳተፋሉ?",
        "served_q": "በቤተ ክርስቲያኑ ኮሚቴ ወይም በአመራር ኃላፊነት አገልግለው ያውቃሉ?",
        "ratings_title": "የኮሚቴና የአመራር ግምገማ",
        "ratings_caption": "5 = በጣም እስማማለሁ • 4 = እስማማለሁ • 3 = ገለልተኛ/እርግጠኛ አይደለሁም • 2 = አልስማማም • 1 = በጣም አልስማማም • N/A = በቂ መረጃ የለኝም",
        "priorities_title": "የአባላት ቅድሚያዎች",
        "priorities_q": "በቀጣይ ከፍተኛ ትኩረት ሊሰጣቸው የሚገቡ ሦስት ዋና ዋና ጉዳዮች የትኞቹ ናቸው?",
        "priorities_help": "እስከ ሦስት ድረስ ይምረጡ።",
        "other_priority": "ሌላውን ቅድሚያ እባክዎ ይግለጹ",
        "feedback_title": "የአባላት አስተያየት",
        "section_feedback": "አማራጭ አስተያየት ወይም ማብራሪያ",
        "section_placeholder": "ስለ ሰጡት ደረጃ ማብራሪያ ወይም ምክረ ሐሳብ መጻፍ ይችላሉ (አማራጭ)።",
        "doing_well": "ቤተ ክርስቲያናችን በጥሩ ሁኔታ እየሠራች ያለችው ምንድን ነው?",
        "needs_improvement": "ከሁሉ በላይ መሻሻል የሚፈልገው የትኛው ዘርፍ ነው?",
        "leadership_suggestions": "ለቤተ ክርስቲያኑ አመራር ወይም ኮሚቴዎች ምን ምክረ ሐሳብ አለዎት?",
        "general_feedback": "አጠቃላይ አስተያየት፣ ምክረ ሐሳብ፣ ስጋት ወይም ሌላ ግብረ መልስ",
        "consent": "ይህን ስም-አልባ መጠይቅ ለማስገባት ዝግጁ ነኝ።",
        "submit": "መጠይቁን አስገባ",
        "consent_warning": "ከማስገባትዎ በፊት የማረጋገጫ ሳጥኑን እባክዎ ይምረጡ።",
        "success": "እናመሰግናለን። ስም-አልባ ምላሽዎ በተሳካ ሁኔታ ተመዝግቧል።",
    },
}


def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn


def init_db():
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            submitted_at TEXT NOT NULL,
            member_tenure TEXT,
            participation_frequency TEXT,
            served_on_committee TEXT,
            priorities TEXT,
            doing_well TEXT,
            needs_improvement TEXT,
            leadership_suggestions TEXT,
            general_feedback TEXT,
            survey_language TEXT DEFAULT 'English',
            survey_version TEXT DEFAULT 'legacy_detailed'
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS ratings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            response_id INTEGER NOT NULL,
            section TEXT NOT NULL,
            question TEXT NOT NULL,
            rating INTEGER,
            FOREIGN KEY(response_id) REFERENCES responses(id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS section_feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            response_id INTEGER NOT NULL,
            section TEXT NOT NULL,
            feedback TEXT NOT NULL,
            UNIQUE(response_id, section),
            FOREIGN KEY(response_id) REFERENCES responses(id)
        )
    """)
    # Backward-compatible migrations: preserve all historical data.
    columns = {row[1] for row in conn.execute("PRAGMA table_info(responses)").fetchall()}
    if "survey_language" not in columns:
        conn.execute("ALTER TABLE responses ADD COLUMN survey_language TEXT DEFAULT 'English'")
    if "survey_version" not in columns:
        conn.execute("ALTER TABLE responses ADD COLUMN survey_version TEXT DEFAULT 'legacy_detailed'")

    conn.commit()
    conn.close()


def save_response(meta, ratings_rows, comments_rows):
    conn = get_conn()
    try:
        with conn:
            cur = conn.execute("""
                INSERT INTO responses (
                    submitted_at, member_tenure, participation_frequency, served_on_committee,
                    priorities, doing_well, needs_improvement, leadership_suggestions,
                    general_feedback, survey_language, survey_version
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                datetime.now().isoformat(timespec="seconds"),
                meta["member_tenure"], meta["participation_frequency"],
                meta["served_on_committee"], " | ".join(meta["priorities"]),
                meta["doing_well"], meta["needs_improvement"],
                meta["leadership_suggestions"], meta["general_feedback"],
                meta["survey_language"], SURVEY_VERSION,
            ))
            response_id = cur.lastrowid
            conn.executemany("""
                INSERT INTO ratings (response_id, section, question, rating)
                VALUES (?, ?, ?, ?)
            """, [(response_id, s, q, r) for s, q, r in ratings_rows])
            conn.executemany("""
                INSERT INTO section_feedback (response_id, section, feedback)
                VALUES (?, ?, ?)
            """, [(response_id, section, feedback) for section, feedback in comments_rows if feedback.strip()])
        return response_id
    finally:
        conn.close()


def load_data():
    conn = get_conn()
    try:
        responses = pd.read_sql_query("SELECT * FROM responses ORDER BY id DESC", conn)
        ratings = pd.read_sql_query("SELECT * FROM ratings", conn)
        feedback = pd.read_sql_query("SELECT * FROM section_feedback", conn)
    finally:
        conn.close()
    return responses, ratings, feedback


def admin_password_ok():
    expected = st.secrets.get("ADMIN_PASSWORD", "change-me")
    if st.session_state.get("admin_authenticated"):
        return True
    with st.form("admin_login"):
        pwd = st.text_input("Admin password", type="password")
        submit = st.form_submit_button("Sign in", width="stretch")
    if submit:
        if pwd == expected:
            st.session_state["admin_authenticated"] = True
            st.rerun()
        else:
            st.error("Incorrect password.")
    return False


def extract_keywords(text_series, top_n=20):
    words = []
    for text in text_series.dropna().astype(str):
        # Supports both Latin text and Ethiopic/Amharic Unicode characters.
        for w in re.findall(r"[A-Za-z']{3,}|[\u1200-\u137F]{2,}", text.lower()):
            if w not in STOPWORDS:
                words.append(w)
    return Counter(words).most_common(top_n)


def section_score_table(ratings):
    active = ratings[ratings["section"].isin(SECTIONS.keys())].copy()
    if active.empty:
        return pd.DataFrame(columns=["section", "average", "responses"])
    temp = active.dropna(subset=["rating"]).copy()
    if temp.empty:
        return pd.DataFrame(columns=["section", "average", "responses"])
    out = temp.groupby("section", as_index=False).agg(
        average=("rating", "mean"),
        responses=("rating", "count"),
    )
    out["average"] = out["average"].round(2)
    return out.sort_values("average", ascending=False)


def section_display(section, language):
    return section if language == "English" else AM_SECTION_NAMES[section]



def section_for_question(question):
    for section, questions in SECTIONS.items():
        if question in questions:
            return section
    return None

def question_display(question, language):
    return question if language == "English" else AM_QUESTIONS[section_for_question(question)]


def priority_display(priority, language):
    return priority if language == "English" else AM_PRIORITIES[priority]


def render_survey():
    # Language selector is outside the form so the whole questionnaire changes immediately.
    language = st.radio(
        "Survey language / የመጠይቁ ቋንቋ",
        ["English", "አማርኛ"],
        horizontal=True,
        key="survey_language_choice",
    )
    ui = SURVEY_UI[language]
    rating_labels = RATING_LABELS_EN if language == "English" else RATING_LABELS_AM

    st.title(ui["church_name"])
    st.subheader(ui["title"])
    st.info(ui["intro"])

    with st.form(f"member_survey_{language}", clear_on_submit=True):
        st.markdown(f"### {ui['background']}")
        c1, c2, c3 = st.columns(3)
        with c1:
            tenure = st.selectbox(
                ui["tenure_q"],
                TENURE_OPTIONS,
                format_func=(lambda x: x) if language == "English" else (lambda x: TENURE_AM[x]),
                key=f"tenure_{language}",
            )
        with c2:
            frequency = st.selectbox(
                ui["frequency_q"],
                FREQUENCY_OPTIONS,
                format_func=(lambda x: x) if language == "English" else (lambda x: FREQUENCY_AM[x]),
                key=f"frequency_{language}",
            )
        with c3:
            served = st.selectbox(
                ui["served_q"],
                SERVED_OPTIONS,
                format_func=(lambda x: x) if language == "English" else (lambda x: SERVED_AM[x]),
                key=f"served_{language}",
            )

        st.markdown("---")
        st.markdown(f"### {ui['ratings_title']}")
        st.caption(ui["ratings_caption"])

        answers = {}
        committee_comments = {}
        for section, questions in SECTIONS.items():
            with st.expander(
                section_display(section, language),
                expanded=(section == "Board / Executive Committee"),
            ):
                q = questions[0]
                answers[(section, q)] = st.radio(
                    question_display(q, language),
                    RATING_KEYS,
                    index=5,  # N/A by default; no forced or assumed neutral rating.
                    horizontal=True,
                    format_func=lambda x, labels=rating_labels: labels[x],
                    key=f"rating_{language}_{section}",
                )
                committee_comments[section] = st.text_area(
                    ui["section_feedback"],
                    placeholder=ui["section_placeholder"],
                    height=90,
                    max_chars=2000,
                    key=f"committee_feedback_{language}_{section}",
                )

        st.markdown("---")
        st.markdown(f"### {ui['priorities_title']}")
        priorities = st.multiselect(
            ui["priorities_q"],
            PRIORITIES,
            max_selections=3,
            help=ui["priorities_help"],
            format_func=lambda x: priority_display(x, language),
            key=f"priorities_{language}",
        )
        other_priority = ""
        if "Other" in priorities:
            other_priority = st.text_input(ui["other_priority"], key=f"other_priority_{language}")

        st.markdown(f"### {ui['feedback_title']}")
        doing_well = st.text_area(ui["doing_well"], height=120, key=f"doing_well_{language}")
        needs_improvement = st.text_area(ui["needs_improvement"], height=120, key=f"needs_improvement_{language}")
        leadership_suggestions = st.text_area(
            ui["leadership_suggestions"], height=120, key=f"leadership_suggestions_{language}"
        )
        general_feedback = st.text_area(
            ui["general_feedback"], height=160, key=f"general_feedback_{language}"
        )

        consent = st.checkbox(ui["consent"], key=f"consent_{language}")
        submitted = st.form_submit_button(ui["submit"], type="primary", width="stretch")

    if submitted:
        if not consent:
            st.warning(ui["consent_warning"])
            return

        final_priorities = [p for p in priorities if p != "Other"]
        if "Other" in priorities and other_priority.strip():
            final_priorities.append(f"Other: {other_priority.strip()}")

        rows = []
        for (section, question), rating in answers.items():
            rows.append((section, question, rating))

        comments_rows = [(section, comment.strip()) for section, comment in committee_comments.items()]
        response_id = save_response({
            "member_tenure": tenure,
            "participation_frequency": frequency,
            "served_on_committee": served,
            "priorities": final_priorities,
            "doing_well": doing_well.strip(),
            "needs_improvement": needs_improvement.strip(),
            "leadership_suggestions": leadership_suggestions.strip(),
            "general_feedback": general_feedback.strip(),
            "survey_language": "English" if language == "English" else "Amharic",
        }, rows, comments_rows)

        st.success(f"{ui['success']}  #{response_id}")


def render_admin():
    st.title("📊 Admin Analytics Dashboard")
    if not admin_password_ok():
        return

    responses, ratings, section_feedback = load_data()
    if responses.empty:
        st.info("No survey responses have been submitted yet.")
        return

    if "survey_language" not in responses.columns:
        responses["survey_language"] = "English"
    responses["survey_language"] = responses["survey_language"].fillna("English")
    responses["survey_version"] = responses["survey_version"].fillna(LEGACY_VERSION)

    version_filter = st.selectbox(
        "Survey questionnaire",
        [SURVEY_VERSION, LEGACY_VERSION],
        format_func=lambda v: (
            "Current condensed survey (one rating per committee)" if v == SURVEY_VERSION
            else "Previous detailed survey (historical responses)"
        ),
    )
    st.caption("Current and historical questionnaires are analyzed separately because their question wording differs.")
    version_responses = responses[responses["survey_version"] == version_filter].copy()

    language_filter = st.selectbox(
        "Survey language filter",
        ["All languages", "English", "Amharic"],
    )

    if language_filter == "All languages":
        filtered_responses = version_responses.copy()
    else:
        filtered_responses = version_responses[version_responses["survey_language"] == language_filter].copy()

    response_ids = set(filtered_responses["id"].tolist())
    filtered_ratings = ratings[ratings["response_id"].isin(response_ids)].copy()
    # Exclude the removed Clergy Affairs section and any other retired section from current analytics.
    filtered_ratings = filtered_ratings[filtered_ratings["section"].isin(SECTIONS.keys())]

    if filtered_responses.empty:
        st.info("No responses match this questionnaire version and language. Choose a different filter or submit a new survey.")
        return

    top1, top2, top3, top4 = st.columns(4)
    top1.metric("Total responses", len(filtered_responses))
    valid_ratings = filtered_ratings["rating"].dropna()
    top2.metric("Overall average", f"{valid_ratings.mean():.2f} / 5" if len(valid_ratings) else "N/A")
    top3.metric("Ratings submitted", int(valid_ratings.count()))
    top4.metric("Most recent response", filtered_responses["submitted_at"].iloc[0][:10])

    st.markdown("---")
    st.subheader("Section performance")
    section_scores = section_score_table(filtered_ratings)
    st.dataframe(section_scores, width="stretch", hide_index=True)
    if not section_scores.empty:
        chart_df = section_scores.set_index("section")[["average"]]
        st.bar_chart(chart_df, horizontal=True)

    st.subheader("Rating distribution")
    dist = filtered_ratings.dropna(subset=["rating"])["rating"].value_counts().sort_index()
    if not dist.empty:
        dist_df = pd.DataFrame({"Rating": dist.index.astype(int), "Count": dist.values})
        st.bar_chart(dist_df.set_index("Rating"))

    st.subheader("Member priorities")
    priority_counter = Counter()
    for item in filtered_responses["priorities"].fillna(""):
        for p in [x.strip() for x in item.split("|") if x.strip()]:
            priority_counter[p] += 1
    if priority_counter:
        priorities_df = pd.DataFrame(priority_counter.most_common(), columns=["Priority", "Count"])
        st.dataframe(priorities_df, width="stretch", hide_index=True)
        st.bar_chart(priorities_df.set_index("Priority"))

    st.subheader("Lowest-scoring questions")
    q = filtered_ratings.dropna(subset=["rating"]).groupby(["section", "question"], as_index=False).agg(
        average=("rating", "mean"),
        responses=("rating", "count")
    )
    if not q.empty:
        q["average"] = q["average"].round(2)
        st.dataframe(q.sort_values("average").head(10), width="stretch", hide_index=True)

    if version_filter == SURVEY_VERSION:
        st.subheader("Committee-specific feedback")
        feedback_options = list(SECTIONS)
        feedback_section = st.selectbox("Select a committee", feedback_options)
        comments_for_section = section_feedback[
            (section_feedback["response_id"].isin(response_ids)) &
            (section_feedback["section"] == feedback_section)
        ].copy()
        st.metric("Comments for selected committee", len(comments_for_section))
        if not comments_for_section.empty:
            comments_for_section = comments_for_section.merge(
                filtered_responses[["id", "submitted_at", "survey_language"]],
                left_on="response_id", right_on="id", how="left"
            ).drop(columns=["id_x", "id_y"], errors="ignore")
            rating_for_section = filtered_ratings[
                filtered_ratings["section"] == feedback_section
            ][["response_id", "rating"]]
            comments_for_section = comments_for_section.merge(
                rating_for_section, on="response_id", how="left"
            )
            columns = ["submitted_at", "survey_language", "rating", "feedback"]
            st.dataframe(comments_for_section[columns], width="stretch", hide_index=True)
            words = extract_keywords(comments_for_section["feedback"])
            if words:
                st.bar_chart(pd.DataFrame(words, columns=["Keyword", "Count"]).set_index("Keyword"))
        else:
            st.caption("No comments have been submitted for this committee yet.")

    st.subheader("Written feedback")
    feedback_field = st.selectbox(
        "Analyze comments from",
        ["doing_well", "needs_improvement", "leadership_suggestions", "general_feedback"],
        format_func=lambda x: {
            "doing_well": "What the Church is doing well",
            "needs_improvement": "Areas needing improvement",
            "leadership_suggestions": "Leadership suggestions",
            "general_feedback": "General feedback",
        }[x],
    )
    comments = filtered_responses[feedback_field].fillna("").astype(str)
    nonempty = comments[comments.str.strip() != ""]
    st.metric("Comments in this category", len(nonempty))

    keywords = extract_keywords(nonempty, top_n=20)
    if keywords:
        kw_df = pd.DataFrame(keywords, columns=["Keyword", "Frequency"])
        st.bar_chart(kw_df.set_index("Keyword"))
        st.dataframe(kw_df, width="stretch", hide_index=True)
    else:
        st.caption("No written comments yet.")

    with st.expander("Read comments"):
        for idx, text in enumerate(nonempty.tolist(), start=1):
            st.markdown(f"**Comment {idx}**")
            st.write(text)
            st.divider()

    st.subheader("Optional background breakdown")
    demo = st.selectbox(
        "Group responses by",
        ["member_tenure", "participation_frequency", "served_on_committee", "survey_language"],
        format_func=lambda x: {
            "member_tenure": "Member tenure",
            "participation_frequency": "Participation frequency",
            "served_on_committee": "Committee / leadership experience",
            "survey_language": "Survey language",
        }[x],
    )
    st.dataframe(
        filtered_responses[demo].value_counts(dropna=False).rename_axis("Group").reset_index(name="Responses"),
        width="stretch",
        hide_index=True,
    )

    st.subheader("Export data")
    responses_csv = filtered_responses.to_csv(index=False).encode("utf-8-sig")
    ratings_csv = filtered_ratings.to_csv(index=False).encode("utf-8-sig")
    c1, c2 = st.columns(2)
    c1.download_button(
        "Download response summary CSV",
        responses_csv,
        "church_survey_responses.csv",
        "text/csv",
        width="stretch",
    )
    c2.download_button(
        "Download detailed ratings CSV",
        ratings_csv,
        "church_survey_ratings.csv",
        "text/csv",
        width="stretch",
    )

    if version_filter == SURVEY_VERSION:
        selected_feedback = section_feedback[
            section_feedback["response_id"].isin(response_ids)
        ].copy()
        st.download_button(
            "Download committee feedback CSV",
            selected_feedback.to_csv(index=False).encode("utf-8-sig"),
            "church_survey_committee_feedback.csv", "text/csv", width="stretch",
        )

    if st.button("Sign out", width="content"):
        st.session_state["admin_authenticated"] = False
        st.rerun()


def render_about():
    st.title("About This Survey")
    st.write(
        "This application was designed for Houston Debre Selam Medhane Alem Ethiopian Orthodox Tewahedo Church "
        "to collect anonymous member feedback and provide leadership with a structured analytics dashboard."
    )
    st.markdown(
        """
        ### Main features
        - Anonymous member survey
        - **English and Amharic member-survey versions**
        - 12 evaluation sections, each with one rating statement and optional written feedback
        - 1–5 rating scale plus N/A
        - Up to three member priorities
        - Open-ended feedback
        - SQLite database storage
        - Password-protected admin dashboard
        - Section averages and rating distributions
        - Priority ranking
        - Lowest-scoring questions
        - English and Amharic keyword analysis of written comments
        - Language and questionnaire-version filters in the admin dashboard
        - Committee-specific written-feedback analytics and CSV export
        - Automatic migration preserving historical survey answers
        - CSV export
        """
    )


init_db()

st.sidebar.title("DSM Church Survey")
page = st.sidebar.radio("Go to", ["Member Survey", "Admin Analytics", "About"])
st.sidebar.caption("Houston Debre Selam Medhane Alem EOT Church")

if page == "Member Survey":
    render_survey()
elif page == "Admin Analytics":
    render_admin()
else:
    render_about()
