import streamlit as st
import database as db
import os
import json

def show_admin_panel():
    st.title("⚙️ Panneau d'Administration")
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📚 Unités", "📝 Leçons & Résumés", "❓ QCM", "📂 Fichiers PDF", "📥 Importation"])
    
    # --- Tab 1: Units Management ---
    with tab1:
        st.header("Gérer les Unités")
        
        # Add New Unit
        with st.form("add_unit_form"):
            st.subheader("Ajouter une nouvelle unité")
            new_unit_name = st.text_input("Nom de l'unité (ex: La Poésie)")
            new_unit_desc = st.text_area("Description")
            submitted = st.form_submit_button("Ajouter")
            if submitted and new_unit_name:
                if db.add_unit(new_unit_name, new_unit_desc):
                    st.success(f"Unité '{new_unit_name}' ajoutée !")
                    st.rerun()
                else:
                    st.error("Erreur : Cette unité existe peut-être déjà.")
        
        st.divider()
        
        # List Existing Units
        st.subheader("Unités existantes")
        units = db.get_all_units()
        if units:
            for u in units:
                c1, c2 = st.columns([3, 1])
                c1.write(f"**{u['name']}** : {u['description']}")
                if c2.button("Supprimer", key=f"del_unit_{u['id']}"):
                    db.delete_unit(u['id'])
                    st.rerun()
        else:
            st.info("Aucune unité créée.")

    # --- Tab 2: Lessons Management ---
    with tab2:
        st.header("Ajouter du Contenu (Leçons/Résumés)")
        
        units = db.get_all_units()
        if not units:
            st.warning("Veuillez d'abord créer une unité dans l'onglet 'Unités'.")
        else:
            unit_options = {u['name']: u['id'] for u in units}
            selected_unit_name = st.selectbox("Choisir l'unité", list(unit_options.keys()), key="lesson_unit_select")
            selected_unit_id = unit_options[selected_unit_name]
            
            with st.form("add_lesson_form"):
                lesson_title = st.text_input("Titre de la leçon")
                lesson_type = st.selectbox("Type", ["lesson", "summary"])
                lesson_content = st.text_area("Contenu (Supporte le Markdown)", height=300, 
                                            help="Utilisez **gras**, *italique*, # titres, etc.")
                
                # Image Uploader for Facebook posts/Exams
                st.markdown("---")
                st.write("📷 Ajouter une image (ex: Photo d'un sujet Facebook)")
                uploaded_img = st.file_uploader("Choisir une image", type=["png", "jpg", "jpeg"])
                
                submitted_lesson = st.form_submit_button("Enregistrer le contenu")
                
                if submitted_lesson and lesson_title:
                    final_content = lesson_content
                    
                    if uploaded_img:
                        # Create static/images directory for Streamlit serving
                        img_dir = os.path.join("static", "images")
                        os.makedirs(img_dir, exist_ok=True)
                        
                        # Save Image
                        img_path = os.path.join(img_dir, uploaded_img.name)
                        with open(img_path, "wb") as f:
                            f.write(uploaded_img.getbuffer())
                        
                        # Append image markdown to content
                        # Files in 'static' are served at root '/'
                        rel_path = f"images/{uploaded_img.name}"
                        final_content += f"\n\n### 🖼️ Document joint\n![{lesson_title}]({rel_path})"
                    
                    if final_content:
                        db.add_lesson(selected_unit_id, lesson_title, final_content, lesson_type)
                        st.success("Contenu enregistré avec succès !")
                        if uploaded_img:
                            st.info(f"Image ajoutée : {uploaded_img.name}")
                    else:
                        st.error("Le contenu ne peut pas être vide.")
            
            st.divider()
            st.caption("Aperçu des leçons existantes dans cette unité :")
            existing_lessons = db.get_lessons_by_unit(selected_unit_id)
            for l in existing_lessons:
                c1, c2 = st.columns([4, 1])
                c1.text(f"{l['type'].upper()} - {l['title']}")
                if c2.button("X", key=f"del_lesson_{l['id']}"):
                    db.delete_lesson(l['id'])
                    st.rerun()

    # --- Tab 3: QCM Management ---
    with tab3:
        st.header("Gérer les Quiz (QCM)")
        
        units = db.get_all_units()
        if not units:
            st.warning("Créez une unité d'aboard.")
        else:
            unit_options_q = {u['name']: u['id'] for u in units}
            sel_unit_name_q = st.selectbox("Choisir l'unité du Quiz", list(unit_options_q.keys()), key="qcm_unit_select")
            sel_unit_id_q = unit_options_q[sel_unit_name_q]
            
            with st.form("add_qcm_form"):
                q_text = st.text_input("Question")
                col_a, col_b, col_c = st.columns(3)
                opt1 = col_a.text_input("Option 1")
                opt2 = col_b.text_input("Option 2")
                opt3 = col_c.text_input("Option 3")
                
                valid_options = [o for o in [opt1, opt2, opt3] if o]
                correct_ans = st.selectbox("Bonne réponse", valid_options if valid_options else ["Remplir options d'abord"])
                
                explanation = st.text_area("Explication (affichée après réponse)")
                
                submitted_q = st.form_submit_button("Ajouter la question")
                
                if submitted_q and q_text and len(valid_options) >= 2 and correct_ans:
                    db.add_question(sel_unit_id_q, q_text, valid_options, correct_ans, explanation)
                    st.success("Question ajoutée !")
            
            st.divider()
            st.caption("Questions existantes pour cette unité :")
            qs = db.get_questions_by_unit(sel_unit_id_q)
            for q in qs:
                c1, c2 = st.columns([4, 1])
                c1.write(f"❓ {q['question_text']}")
                if c2.button("Suppr", key=f"del_q_{q['id']}"):
                    db.delete_question(q['id'])
                    st.rerun()

    # --- Tab 4: PDF Management ---
    with tab4:
        st.header("Gestion des Documents PDF")
        
        units = db.get_all_units()
        if not units:
            st.warning("Créez une unité d'aboard.")
        else:
            unit_options_p = {u['name']: u['id'] for u in units}
            sel_unit_name_p = st.selectbox("Lier à l'unité", list(unit_options_p.keys()), key="pdf_unit_select")
            sel_unit_id_p = unit_options_p[sel_unit_name_p]
            
            uploaded_file = st.file_uploader("Choisir un fichier PDF", type=["pdf"])
            file_title = st.text_input("Titre du document (ex: Sujet Bac 2024)")
            doc_type = st.selectbox("Type", ["exam", "practice", "summary", "other"])
            
            if st.button("Uploader et Enregistrer"):
                if uploaded_file and file_title:
                    # Save file
                    save_dir = os.path.join("assets", "pdfs")
                    os.makedirs(save_dir, exist_ok=True)
                    file_path = os.path.join(save_dir, uploaded_file.name)
                    
                    with open(file_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    
                    # Log to DB
                    db.add_resource(sel_unit_id_p, file_title, file_path, doc_type)
                    st.success(f"Fichier {uploaded_file.name} sauvegardé !")
                    st.rerun()
                else:
                    st.error("Veuillez choisir un fichier et un titre.")
            
            st.divider()
            st.subheader("Fichiers dans cette unité")
            pdfs = db.get_resources_by_unit(sel_unit_id_p)
            for p in pdfs:
                c1, c2 = st.columns([4, 1])
                c1.write(f"📄 {p['title']} ({p['type']})")
                if c2.button("Suppr", key=f"del_pdf_{p['id']}"):
                    db.delete_resource(p['id'])
                    # Optional: delete actual file, but keeping it simple for now
                    st.rerun()
