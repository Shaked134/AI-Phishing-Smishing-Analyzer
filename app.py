import streamlit as st
from phishing_analyzer import PhishingAnalyzer

# הגדרות עיצוב בסיסיות של העמוד (כותרת ואייקון ללשונית בדפדפן)
st.set_page_config(page_title="מערכת AI לזיהוי פישינג", page_icon="🛡️", layout="centered")

# כתיבה מימין לשמאל (RTL) כדי שהעברית תיראה מושלם ומיושרת ימינה
st.markdown("""
    <style>
    .reportview-container .main .block-container{ max-width: 700px; }
    h1, h2, h3, p, span, div, label, input, button {
        direction: RTL;
        text-align: right;
    }
    div[data-testid="stTextInput"] label {
        float: right;
    }
    </style>
""", unsafe_allow_html=True)

# כותרת האתר
st.title("🛡️ מערכת AI לניתוח וזיהוי הודעות פישינג")
st.write("הזיני את פרטי ההודעה החשודה, והבינה המלאכותית תבצע עבורך ניתוח אבטחה מעמיק.")

# יצירת תיבות הקלט (Inputs)
phone_input = st.text_input("שם השולח / מספר טלפון:", placeholder="לדוגמה: GetTaxBack או 052-XXXXXXX")
message_input = st.text_area("תוכן ההודעה המלא:", placeholder="הדביקי כאן את הטקסט של ההודעה שקיבלת...")
link_input = st.text_input("הקישור המצורף (אם קיים):", placeholder="לדוגמה: https://example.com")

# כפתור הבדיקה
if st.button("בדקי הודעה 🔍"):
    # בדיקה שהמשתמש הזין לפחות תוכן או שולח
    if not phone_input and not message_input:
        st.warning("אנא מלאי את פרטי ההודעה כדי להתחיל בניתוח.")
    else:
        with st.spinner("מנתח את הנתונים בעזרת הבינה המלאכותית... ⏳"):
            try:
                # קריאה למחלקה שיצרת בקובץ הקוד הקודם
                analyzer = PhishingAnalyzer()
                report = analyzer.analyze_message(
                    phone_number=phone_input if phone_input else "לא צוין",
                    message_text=message_input if message_input else "לא צוין",
                    link=link_input if link_input else "לא צוין"
                )

                st.success("הניתוח הושלם בהצלחה!")

                # תצוגת התוצאות בהתאם לרמת הסיכון
                st.subheader("📋 דוח תוצאות הניתוח")

                # הצגת כרטיסייה צבעונית לפי חומרת הסיכון
                if report.is_phishing:
                    st.error(f"🚨 החלטה סופית: {report.verdict} (מדד סיכון: {report.risk_score}/100)")
                else:
                    st.success(f"✅ החלטה סופית: {report.verdict} (מדד סיכון: {report.risk_score}/100)")

                # פירוט האנליזה והמלצות
                st.write("### 🔍 פירוט האנליזה המורחב:")
                st.info(report.analysis_details)

                st.write("### 💡 המלצות לפעולה:")
                st.warning(report.Recommendations)

            except Exception as e:
                st.error(f"קרתה שגיאה בתקשורת עם ה-AI: {e}")