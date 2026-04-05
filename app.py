import streamlit as st
import database as db
from admin_view import show_admin_panel
import utils.auth as auth
import os

# --- Page Config ---
st.set_page_config(
    page_title="20 en bac français",
    page_icon="📚",
    layout="wide"
)

# --- Initialize DB ---
if "db_initialized" not in st.session_state:
    db.init_db()
    st.session_state["db_initialized"] = True

def load_css():
    with open("assets/style.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

def main():
    load_css()
    
    # --- Sidebar ---
    st.sidebar.title("📚 Navigation")
    
    app_mode = st.sidebar.selectbox("Mode", ["Étudiant", "Administrateur"])
    
    if app_mode == "Administrateur":
        if auth.check_password():
            show_admin_panel()
            st.sidebar.divider()
            if st.sidebar.button("Déconnexion"):
                auth.logout()
                st.rerun()
        return

    # --- Student Mode ---
    # Dynamic Navigation based on Units
    units = db.get_all_units()
    
    if not units:
        st.title("🎓 Assistant Bac de Français")
        st.info("👋 Bienvenue ! Aucun contenu n'est encore disponible. L'administrateur doit ajouter des unités.")
        return

    # Create a nice menu
    with st.sidebar:
        st.markdown("### Modules")
        # Global selection including Home and Exams
        options = ["Accueil", "📋 Sujets & Examens"] + [u['name'] for u in units]
        selection = st.radio("Navigation", options, label_visibility="collapsed")
        
        st.divider()
        st.caption("🚀 Objectif Mention Très Bien")
    
    if selection == "Accueil":
        show_home()
    elif selection == "📋 Sujets & Examens":
        show_global_exams()
    else:
        # Find selected unit object
        selected_unit = next((u for u in units if u['name'] == selection), None)
        if selected_unit:
            show_unit_content(selected_unit)

def show_global_exams():
    st.title("📋 Sujets & Examens")
    st.markdown("Révisez avec les sujets des années précédentes.")
    
    # Get all resources where type is 'exam'
    # Adding a helper in db would be best, but for now we filter in python or add a query
    # Let's iterate over units and collect exams (simple for MVP)
    units = db.get_all_units()
    
    exam_found = False
    for u in units:
        resources = db.get_resources_by_unit(u['id'])
        # Filter for exams
        exams = [r for r in resources if r['type'] == 'exam']
        
        if exams:
            exam_found = True
            with st.expander(f"📂 {u['name']}", expanded=True):
                for res in exams:
                     c1, c2 = st.columns([4, 1])
                     c1.markdown(f"📄 **{res['title']}**")
                     
                     try:
                         with open(res['file_path'], "rb") as f:
                             c2.download_button(
                                 label="⬇️ PDF",
                                 data=f,
                                 file_name=os.path.basename(res['file_path']),
                                 mime="application/pdf"
                             )
                     except FileNotFoundError:
                         c2.error("Fichier introuvable.")
    
    if not exam_found:
        st.info("Aucun sujet d'examen disponible pour le moment. L'administrateur doit en ajouter dans 'Fichiers PDF' avec le type 'Exam'.")


def show_home():
    st.title("👋 Bienvenue sur Bac Français Helper")
    
    # Hero Section
    st.markdown("""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; border-radius: 15px; color: white; margin-bottom: 30px;">
        <h2>Prêt pour le Bac de Français ?</h2>
        <p style="font-size: 1.2em;">Révisez efficacement avec nos fiches, quiz et annales.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Key Stats (Mockup for motivation)
    col1, col2, col3 = st.columns(3)
    col1.metric("Jours restants", "137", "-1 jour")
    col2.metric("Unités disponibles", f"{len(db.get_all_units())}")
    col3.metric("Votre série", "🔥 3 jours", "Keep going!")
    
    st.divider()
    
    col_a, col_b = st.columns([2, 1])
    
    with col_a:
        st.subheader("🎯 Comment utiliser cette app ?")
        st.info("1. Sélectionnez un **Module** dans le menu latéral.")
        st.info("2. Lisez le **Cours** pour maitriser les concepts.")
        st.info("3. Testez-vous avec le **Quiz**.")
        st.info("4. Téléchargez les **Documents** pour approfondir.")
        
    with col_b:
        st.subheader("💡 Conseil du jour")
        st.warning("« N'apprenez pas seulement des citations, comprenez-les ! Une citation mal expliquée est pire qu'aucune citation. »")

def show_unit_content(unit):
    st.subheader(f"📂 {unit['name']}")
    st.caption(f"*{unit['description']}*")
    
    tab_cours, tab_quiz, tab_docs = st.tabs(["📖 Cours & Résumés", "❓ Quiz & Test", "📄 Documents PDF"])
    
    # --- Tab Cours ---
    with tab_cours:
        lessons = db.get_lessons_by_unit(unit['id'])
        if lessons:
            for l in lessons:
                with st.expander(f"{l['type'].title()} : {l['title']}", expanded=True):
                    st.markdown(l['content'])
        else:
            st.info("Pas encore de leçon disponible pour cette unité.")

    # --- Tab Quiz ---
    with tab_quiz:
        questions = db.get_questions_by_unit(unit['id'])
        if questions:
            st.markdown("### 📝 Testez vos connaissances")
            progress = 0
            score = 0
            total = len(questions)
            
            for i, q in enumerate(questions):
                st.markdown(f"**Q{i+1}. {q['question_text']}**")
                
                # Use a specific key for each question to maintain state
                key = f"q_{unit['id']}_{q['id']}"
                
                # Check if answer already submitted in session state
                if key not in st.session_state:
                    st.session_state[key] = {"answered": False, "correct": False}

                # Radio button
                user_choice = st.radio(
                    "Options", 
                    q['options'], 
                    key=f"radio_{key}", 
                    label_visibility="collapsed",
                    disabled=st.session_state[key]["answered"] # Disable if answered
                )
                
                # Validate Button
                if not st.session_state[key]["answered"]:
                    if st.button("Valider", key=f"btn_{key}"):
                        st.session_state[key]["answered"] = True
                        if user_choice == q['correct_answer']:
                             st.session_state[key]["correct"] = True
                        else:
                             st.session_state[key]["correct"] = False
                        st.rerun()
                
                # Show feedback
                if st.session_state[key]["answered"]:
                    if st.session_state[key]["correct"]:
                        st.success("✅ Correct !")
                        score += 1
                    else:
                        st.error(f"❌ Incorrect. La bonne réponse est : **{q['correct_answer']}**")
                    st.caption(f"ℹ️ {q['explanation']}")
                
                if st.session_state[key]["answered"]:
                    progress += 1
                
                st.divider()
            
            # Global Score
            if progress > 0:
                st.progress(progress / total)
                st.caption(f"Progression : {progress}/{total}")
        else:
            st.write("Aucun quiz pour le moment.")

    # --- Tab Documents ---
    with tab_docs:
        resources = db.get_resources_by_unit(unit['id'])
        if resources:
            st.write("Téléchargez les documents pour réviser hors ligne.")
            for res in resources:
                with st.container():
                    c1, c2 = st.columns([4, 1])
                    c1.markdown(f"📄 **{res['title']}**")
                    c1.caption(f"Type : {res['type']}")
                    
                    try:
                        with open(res['file_path'], "rb") as f:
                            btn = c2.download_button(
                                label="⬇️ Télécharger",
                                data=f,
                                file_name=os.path.basename(res['file_path']),
                                mime="application/pdf"
                            )
                    except FileNotFoundError:
                        c2.error("Fichier introuvable.")
                    st.divider()
        else:
            st.info("Aucun document PDF disponible.")

if __name__ == "__main__":
    main()
