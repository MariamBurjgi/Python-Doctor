import streamlit as st
import google.generativeai as genai

# --- 1. კონფიგურაცია ---
st.set_page_config(page_title="Code Doctor", page_icon="🐍", layout="centered")

# გასაღების აღება სეიფიდან
try:
    api_key = st.secrets["GOOGLE_API_KEY"]
    genai.configure(api_key=api_key)
except Exception:
    st.error("⚠️ გასაღები ვერ ვიპოვე secrets.toml-ში!")
    st.stop()

# --- 2. მოდელის ავტომატური პოვნა (Auto-Detect) ---
# მე აღარ ვარჩევ სახელს ხელით. მე ვთხოვ Google-ს, მომცეს მუშა მოდელი.

found_model = None

try:
    # ვეძებ ხელმისაწვდომ მოდელებს
    for m in genai.list_models():
        # მე მინდა ისეთი მოდელი, რომელსაც შეუძლია "generateContent" (ტექსტის წერა)
        if 'generateContent' in m.supported_generation_methods:
            # პრიორიტეტს ვანიჭებ flash-ს (სწრაფია) ან pro-ს
            if 'flash' in m.name:
                found_model = m.name
                break # ვიპოვე და გავჩერდი
            elif 'pro' in m.name and found_model is None:
                found_model = m.name
    
    # თუ ვერც flash და ვერც pro ვერ ვიპოვე, ვიღებ პირველივე შემხვედრს
    if found_model is None:
        # თავიდან ვეძებ სიას
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                found_model = m.name
                break

except Exception as e:
    st.error(f"ვერ დავუკავშირდი Google-ს: {e}")
    st.stop()

# თუ მაინც ვერაფერი ვიპოვე
if not found_model:
    st.error("❌ ვერცერთი მოდელი ვერ მოიძებნა შენს გასაღებზე.")
    st.stop()

# მე ვაყენებ ნაპოვნ მოდელს!
model = genai.GenerativeModel(found_model)

# --- 3. დიზაინი ---
st.title("🐍 Python Code Doctor")
# ეკრანზე გამოვიტან, რომელი მოდელი იპოვა სისტემამ (რომ ვიცოდეთ)
st.caption(f"🤖 სისტემა მუშაობს მოდელზე: `{found_model}`")

code_input = st.text_area("შენი კოდი:", height=200, placeholder="print('Hello')...")

col1, col2, col3 = st.columns(3)
with col1: btn_explain = st.button("📖 ამიხსენი", use_container_width=True)
with col2: btn_debug = st.button("🐞 შეცდომები", use_container_width=True)
with col3: btn_refactor = st.button("✨ გაუმჯობესება", use_container_width=True)

# --- 4. ლოგიკა ---
action = None
if btn_explain: action = "ამიხსენი ეს კოდი მარტივად, ქართულად."
if btn_debug: action = "იპოვე შეცდომები, გაასწორე და ამიხსენი ქართულად."
if btn_refactor: action = "გააუმჯობესე ეს კოდი და ამიხსენი ცვლილებები."

if action and code_input:
    with st.spinner("ექიმი მუშაობს... 🩺"):
        try:
            prompt = f"როლი: Python Expert.\nდავალება: {action}\nკოდი:\n{code_input}"
            response = model.generate_content(prompt)
            st.markdown("### 📝 პასუხი:")
            st.markdown(response.text)
        except Exception as e:
            st.error(f"შეცდომა: {e}")
elif action:
    st.warning("ჯერ კოდი ჩაწერე!")