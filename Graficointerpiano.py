import streamlit as st
from streamlit_option_menu import option_menu
import plotly.express as px
import pandas as pd
import numpy as np
import math
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from fpdf import FPDF
import base64

# CONFIGURAZIONE STILE
st.set_page_config(page_title="Dimensionamento Strutture Legno",page_icon="🏡", layout="wide", initial_sidebar_state="expanded")


# --- 1. TABELLE ---
# ---  DATI CONIFERE (Classe C) ---
data_c = {
    "PARAMETRO": ["f_m,k", "f_v,k", "E_0,mean", "M_m"],
    "C14": [14.0, 3.0, 7.00, 3.43],
    "C16": [16.0, 3.2, 8.00, 3.63],
    "C18": [18.0, 3.4, 9.00, 3.73],
    "C20": [20.0, 3.6, 9.50, 3.92],
    "C22": [22.0, 3.8, 10.00, 4.02],
    "C24": [24.0, 4.0, 11.00, 4.12],
    "C27": [27.0, 4.0, 11.50, 4.22],
    "C30": [30.0, 4.0, 12.00, 4.51],
    "C35": [35.0, 4.0, 13.00, 4.61],
    "C40": [40.0, 4.0, 14.00, 4.71],
    "C45": [45.0, 4.0, 15.00, 4.81],
    "C50": [50.0, 4.0, 16.00, 5.10]
}
# ---  DATI LATIFOGLIE (Classe D) ---
data_d = {
    "PARAMETRO": ["f_m,k", "f_v,k", "E_0,mean", "M_m"],
    "D18": [18.0, 3.5, 9.50, 5.59],
    "D24": [24.0, 3.7, 10.00, 5.69],
    "D30": [30.0, 4.0, 11.00, 6.28],
    "D40": [40.0, 4.2, 13.00, 6.47],
    "D50": [50.0, 4.5, 14.00, 7.26],
    "D60": [60.0, 4.8, 17.00, 8.24],
    "D70": [70.0, 5.0, 20.00, 9.42],
    "D80": [80.0, 5.0, 24.00, 10.59]
}
# --- DATI LAMELLARE INCOLLATO (GL_h) ---
data_glh = {
    "PARAMETRO": ["f_m,k", "f_v,k", "E_0,mean", "M_m"],
    "GL20h": [20.0, 3.5, 10.40, 3.82],
    "GL24h": [24.0, 3.5, 11.50, 3.92],
    "GL28h": [28.0, 3.5, 12.50, 4.12],
    "GL32h": [32.0, 3.5, 13.50, 4.31]
}
# --- DATI LAMELLARE COMBINATO (GL_c) ---
data_glc = {
    "PARAMETRO": ["f_m,k", "f_v,k", "E_0,mean", "M_m"],
    "GL20c": [20.0, 3.5, 10.40, 3.82],
    "GL24c": [24.0, 3.5, 11.00, 3.92],
    "GL28c": [28.0, 3.5, 12.50, 4.12],
    "GL32c": [32.0, 3.5, 13.50, 4.31]
}
# --- DATI carichi materiali ---
data_cem = {
    "PARAMETRO1": ["Carico"],
    "Cls ordinario": [24],
    "Cls armato (e/o pre-compresso)":[25],
    "Cls leggeri":[17],
    "Cls pesanti":[39],
    "Intonaco":[20]
}
data_lap = {
    "PARAMETRO1": ["Carico"],
    "Granito": [27],
    "Gres":[22],
    "Ceramica (pavimenti)":[14],
    "Pignatta (20x40)":[8]
}
data_par = {
    "PARAMETRO1": ["Carico"],
    "Rovere": [7.1],
    "Acero - faggio":[6.5],
    "Abete":[5]
}
data_leg = {
    "PARAMETRO1": ["Carico"],
    "Conifere e pioppi": [5],
    "Latifoglie":[7],
    "Assito tavole quercia":[4.2]
}
data_iso = {
    "PARAMETRO1": ["Carico"],
    "Lana di vetro": [0.4],
    "Polistirolo":[0.2]
}
data_imp = {
    "PARAMETRO1": ["Carico"],
    "manto impermeabilizzante (guaina)": [0.1],  #kN/m^2
    "manto impermeabilizzante (catrame)": [0.3],
    "manto impermeabilizzante (bitume)": [0.8]
}
data_zona = {
    "PARAMETRO": ["Carico", "Province indicative"],
    "Zona I (Alpina/Nord)": [2.00, "Valle d'Aosta, Belluno, Sondrio, Torino, Bergamo, ecc."],
    "Zona II (Mediterranea/Pianura)": [1.50, "Milano, Bologna, Novara, Varese, Ancona, ecc."],
    "Zona III (Appenninica/Centro)": [1.00, "Verona, Firenze, Perugia, Roma, Campobasso, ecc."],
    "Zona IV (Costiera/Sud)": [0.60, "Napoli, Bari, Cagliari, Palermo, Reggio Calabria, ecc."]
}
data_uso = {
    "PARAMETRO": ["Classe d'Uso", "Coefficiente Cu", "Dettaglio"],
    "Classe I (Uso occasionale)": [1, 0.7, "Costruzioni con presenza solo occasionale di persone (es. stalle, magazzini)."],
    "Classe II (Uso normale)": [2, 1.0, "Edifici senza funzioni pubbliche essenziali (es. case, uffici, negozi)."],
    "Classe III (Affollamenti)": [3, 1.5, "Scuole, cinema, chiese o industrie con attività pericolose."],
    "Classe IV (Funzioni strategiche)": [4, 2.0, "Ospedali, caserme, centri operativi di protezione civile."]
}
data_coperture = {
    "PARAMETRO": ["Tipo Materiale", "Carico"],
    "Tegole Laterizio": ["Laterizi", 0.45],
    "Tegole Cemento": ["Cementizi", 0.55],
    "Lamiera Acciaio": ["Metalli", 0.10],
    "Pannello Sandwich": ["Isolanti", 0.15],
    "Ardesia": ["Lapidei", 0.40],
    "Fibrocemento": ["Composti", 0.20],
    "Guaina Bituminosa": ["Impermeabilizzanti", 0.05],
    "Tetto Verde": ["Bio-edilizia", 1.20]
}
data_amb = {
    "PARAMETRO": ["Categoria", "Carico"],
    "Residenziale (Cat. A)": ["A", 2.00],
    "Uffici non aperti al pubblico (Cat. B1)": ["B", 2.00],
    "Uffici aperti al pubblico (Cat. B2)": ["B", 3.00],
    "Ospedali, scuole, ristoranti (Cat. C1)": ["C", 3.00],
    "Balconi, scale, cinema, teatri (Cat. C2)": ["C", 4.00],
    "Musei, palestre, stazioni (Cat. C3)": ["C", 5.00],
    "Negozi (Cat. D1)": ["D", 4.00],
    "Centri commerciali, librerie (Cat. D2)": ["D", 5.00],
    "Biblioteche, archivi, magazzini (Cat. E1)": ["E", 6.00],
    "Rimesse e parcheggi < 30 kN (Cat. F)": ["F", 2.50],
    "Coperture manutenzione (Cat. H1)": ["H", 0.50]
}
data_coefsic = {
    "PARAMETRO": ["Coeff.sic."],
    "Permanente": [0.6],
    "Lunga durata": [0.7],
    "Media durata": [0.8],
    "Breve durata": [0.9],
    "Istantaneo":[1]
}
data_vincoli = {
    "PARAMETRO": ["Coeff.beta","Descrizione"],
    "Cerniera - Cerniera": [1,"Caso Base (Euler 1)"],
    "Incastro - Cerniera": [0.7,"Un'estremità bloccata, l'altra libera di ruotare"],
    "Incastro - Incastro": [0.5,"Entrambe le estremità bloccate"],
    "Incastro - Libero": [2,"Un'estremità bloccata, l'altra libera (mensola)"]
}

# Conversione in DataFrame e impostazione Indice per estrazione dati
df_c = pd.DataFrame(data_c).set_index("PARAMETRO")
df_d = pd.DataFrame(data_d).set_index("PARAMETRO")
df_glh = pd.DataFrame(data_glh).set_index("PARAMETRO")
df_glc = pd.DataFrame(data_glc).set_index("PARAMETRO")
df_cem = pd.DataFrame(data_cem).set_index("PARAMETRO1")
df_lap = pd.DataFrame(data_lap).set_index("PARAMETRO1")
df_par = pd.DataFrame(data_par).set_index("PARAMETRO1")
df_leg = pd.DataFrame(data_leg).set_index("PARAMETRO1")
df_iso = pd.DataFrame(data_iso).set_index("PARAMETRO1")
df_imp = pd.DataFrame(data_imp).set_index("PARAMETRO1")
df_coperture = pd.DataFrame(data_coperture).set_index("PARAMETRO")
df_uso = pd.DataFrame(data_uso).set_index("PARAMETRO")
df_zona = pd.DataFrame(data_zona).set_index("PARAMETRO")
df_amb = pd.DataFrame(data_amb).set_index("PARAMETRO")
df_csicur = pd.DataFrame(data_coefsic).set_index("PARAMETRO")
df_vin = pd.DataFrame(data_vincoli).set_index("PARAMETRO")

# elenchi

tipo_legname = {
    "Conifere": df_c,
    "Latifoglie": df_d,
    "Lamellare Incollato": df_glh,
    "Lamellare Massiccio": df_glc
    }
tipo_pav = {
    "Cementi": df_lap,
    "Parquet": df_par
    }
tipo_copertura = {
    "Cementi": df_cem,
    "Lapideo": df_lap,
    "Coperture": df_coperture
    }

# GRAFICI
col_led1_i = "🟥" # Grigio o neutro
col_led2_i = "🟥"
col_led3_i = "🟥"
col_led1_c = "🟥" 
col_led2_c = "🟥"
col_led3_c = "🟥"

st.sidebar.title(f"🏡️***STRUTTURA IN LEGNO***")
st.sidebar.caption(f"*Ing. Matteo Borsani*")
st.sidebar.divider()

# --- SIDEBAR: INPUT GENERALI ---
st.sidebar.header(f"***Dati di input***")
with st.sidebar.expander(f":deciduous_tree: ***TIPO DI LEGNO***"):
        options_legno = list(tipo_legname.keys())
        default_legno_idx = options_legno.index("Lamellare Incollato") if "Lamellare Incollato" in options_legno else 0
        scelta_legno = st.selectbox("*Seleziona Tipo di legno*",options=options_legno,index=default_legno_idx, key="tipo_legno")
        df_legno = tipo_legname[scelta_legno]
        options_classe = list(df_legno.columns)
        default_classe_idx = options_classe.index("GL24h") if "GL24h" in options_classe else 0
        scelta_classe_legno = st.selectbox("*Seleziona Classe di resistenza*", options=options_classe, index=default_classe_idx, key="classe_legno")
        
        f_mk = df_legno.loc["f_m,k", scelta_classe_legno]
        f_vk = df_legno.loc["f_v,k", scelta_classe_legno]
        e_mean = df_legno.loc["E_0,mean", scelta_classe_legno]
        p_medio = df_legno.loc["M_m", scelta_classe_legno]        
        
with st.sidebar.expander(f"🧱 ***DIMENSIONI STRUTTURALI***"):
        l_max_cm = st.number_input(f"*Luce massima (cm)*", value=500, max_value=1000, step=1)
        l_min_cm = st.number_input(f"*Luce minima (cm)*", value = 300, max_value=1000, step=1)
        n_piano = st.slider(f"*Numero di piani fuori suolo*",1,4,2)
        h_piano = st.number_input(f"*Altezza del piano (cm)*", value=300,min_value=140, max_value=800, step=5)
        int_travett = st.number_input(f"*Interasse travetti (cm)*", value=80, step=1)
        if n_piano > 2:
            st.info(f"*Per solai interpiano, spessori e carichi sono considerati uguali.*")
            
with st.sidebar.expander(f"📄 ***TECNICI***"):
        options_zona = list(df_zona.keys())
        options_zona_idx = options_zona.index("Zona II (Mediterranea/Pianura)") if "Zona II (Mediterranea/Pianura)" in options_zona else 0
        scelta_zona = st.selectbox("*Carico neve*",options=options_zona,index=options_zona_idx, key="tipo_zona")
        options_amb = list(df_amb.keys())
        options_amb_idx = options_amb.index("Residenziale (Cat. A)") if "Residenziale (Cat. A)" in options_amb else 0
        scelta_amb = st.selectbox("*Categoria ambiente*",options=options_amb,index=options_amb_idx, key="tipo_amb")
        options_sic = list(df_csicur.keys())
        options_sic_idx = options_sic.index("Media durata") if "Media durata" in options_sic else 0
        scelta_sic = st.selectbox("*Coefficiente di sicurezza*",options=options_sic,index=options_sic_idx, key="tipo_sic")
        scelta_modif = st.selectbox("*Coefficiente di modificazione*",[0.6,0.8,2], index=1)
        scelta_vin = st.selectbox("*Coefficiente di vincolo*",options=list(df_vin.keys()), key="tipo_vinc")


# --- LAYOUT A SCHEDE (TABS) ---
colonna1 ,colonna2 = st.columns(2)
with colonna1:
        with st.expander(f"📄 ***DATI SCELTI***"):
                carico_zona= df_zona.loc["Carico", scelta_zona]
                des_zona = df_zona.loc["Province indicative", scelta_zona]
                carico_amb = df_amb.loc["Carico", scelta_amb]
                eo_mean_mm = e_mean *1000
                colonna3 ,colonna4 = st.columns(2)
                with colonna3:
                        st.write(f"*Classe Legno*")
                        st.write(f"*Flessione*")
                        st.write(f"*Taglio*")
                        st.write(f"*Elasticità*")
                        st.write(f"*Massa volumica*")
                        st.divider()
                        st.write(f"*Carico neve*")
                        st.write(f"*Carico variabile*")
                with colonna4:
                        st.write(f"**{scelta_classe_legno}**")
                        st.write(f"**{f_mk:.2f} N/mm²**")
                        st.write(f"**{f_vk:.2f} N/mm²**")
                        st.write(f"**{eo_mean_mm:.0f} N/mm²**")
                        st.write(f"**{p_medio:.2f} kN/m³**")
                        st.divider()
                        st.write(f"**{carico_zona:.2f} kN/m²**")
                        st.write(f"**{carico_amb:.2f} kN/m²**")
                
with colonna2:
        with st.expander(f"📄 ***NORMATIVA NTC 2018***"):
                # Creazione dei dati per la tabella
                dati_normativa = {
                    "Elemento Strutturale": [
                        "Rapporto Trave Princ.", 
                        "Rapporto Travetto", 
                        "Rapporto Trave a Sbalzo", 
                        "Rapporto Basi"
                    ],
                    "Rapporto": [
                        "L_max / 18", 
                        "L_max / 25", 
                        "L_max / 10", 
                        "h_trave / 2"
                    ]
                }
                st.table(dati_normativa)
                        
with st.expander(f"📐 ***SOLAI***"):
        tab_a, tab_b, tab_c = st.tabs (["SPESSORI", "MATERIALI", "CARICHI"])
        with tab_a:
                with st.expander(f"SOLAIO DI COPERTURA"):
                        col_a1 ,col_a2,col_a3,col_a4 = st.columns(4)
                        with col_a1:
                            materiale_c = st.number_input(f"*Materiale di copertura (cm)*", value=5,min_value=1, max_value=50, step=1)
                            gettata_c = st.number_input(f"*Gettata di copertura (cm)*", value=5,min_value=5, max_value=20,step=1)
                        with col_a2:    
                            guaina_c = st.number_input(f"*Strati guaina imperm.*", value=1,min_value=1, max_value=4,step=1)
                            isot_c = st.number_input(f"*Isolante termico (cm)*", value=5,min_value=1, max_value=10,step=1)
                        with col_a3:
                            massetto_c = st.number_input(f"*Massetto (cm)*", value=10,min_value=1,max_value=50,step=5)
                            assito_c = st.number_input(f"*Assito (cm)*", value=3,min_value=1,max_value=10,step=1)
                        with col_a4:
                            isolante_c = st.number_input(f"*Isolante (cm)*", value=10,min_value=1, max_value=40,step=1)
                            intonaco_c = st.number_input(f"*Intonaco (cm)*", value=1.0,min_value=0.4,max_value=4.0,step=0.2)
                        spess_tot_c = materiale_c+guaina_c+isot_c+gettata_c+isolante_c+massetto_c+assito_c+intonaco_c
                        st.write(f"*Spessore totale pacchetto solaio*: **{spess_tot_c} cm**")
                        st.divider()
                        # Parametri geometrici travetti
                        w_tr = 12   # larghezza travetto
                        h_tr = 20   # altezza travetto
                        # Creazione della figura
                        fig1, ax = plt.subplots(figsize=(10, 6))
                        ax.set_title(f"Stratigrafia solaio")
                        # --- 1. STRATI SOTTO I TRAVETTI ---
                        # Intonaco (sotto i travetti)
                        rect_int = patches.Rectangle((0, -intonaco_c), w_tr*2 + int_travett , intonaco_c, 
                                                    linewidth=1, edgecolor='grey', facecolor='#EAEAEA', label='Intonaco')
                        ax.add_patch(rect_int)
                        # --- 2. TRAVETTI ---
                        rect1 = patches.Rectangle((0, 0), w_tr, h_tr, linewidth=2, edgecolor='#8B4513', facecolor='#A0522D', label='Travetti')
                        rect2 = patches.Rectangle((w_tr + int_travett, 0), w_tr, h_tr, linewidth=2, edgecolor='#8B4513', facecolor='#A0522D')
                        ax.add_patch(rect1)
                        ax.add_patch(rect2)
                        # --- 3. STRATI TRA I TRAVETTI ---
                        # Isolante (Giallo, riempie lo spazio dell'interasse)
                        if isolante_c > 0:
                            # Limitiamo l'altezza visiva dell'isolante all'altezza del travetto per coerenza grafica
                            h_iso_vis = min(isolante_c, h_tr) 
                            rect_iso = patches.Rectangle((w_tr, 0), int_travett, h_iso_vis, 
                                                        linewidth=1, edgecolor='#CCCC00', facecolor='#FFFFE0', hatch='x', label='Isolante')
                            ax.add_patch(rect_iso)
                        # --- 4. STRATI SOPRA I TRAVETTI ---
                        current_y = h_tr # Partiamo dalla cima del travetto
                        # Assito
                        rect_ass = patches.Rectangle((0, current_y), w_tr*2 + int_travett, assito_c, 
                                                    linewidth=1, edgecolor='#6F4E37', facecolor='#DEB887', hatch='/', label='Assito')
                        ax.add_patch(rect_ass)
                        current_y += assito_c
                        # Massetto
                        rect_mass = patches.Rectangle((0, current_y), w_tr*2 + int_travett, massetto_c, 
                                                        linewidth=1, edgecolor='#808080', facecolor='#C0C0C0', hatch='..', label='Massetto')
                        ax.add_patch(rect_mass)
                        current_y += massetto_c
                        # Isolante termico
                        rect_isot = patches.Rectangle((0, current_y), w_tr*2 + int_travett, isot_c, 
                                                            linewidth=1, edgecolor='#FFB482', facecolor='#FFF3E0', hatch='x', label='Isolante termico')
                        ax.add_patch(rect_isot)
                        current_y += isot_c
                        # Guaina (rappresentata come linea spessa scura)
                        rect_gua = patches.Rectangle((0, current_y), w_tr*2 + int_travett, 0.5, 
                                                    linewidth=1, edgecolor='black', facecolor='#333333', label='Guaina')
                        ax.add_patch(rect_gua)
                        current_y += 0.5 # spessore convenzionale grafico
                        # Gettata
                        rect_get = patches.Rectangle((0, current_y), w_tr*2 + int_travett, gettata_c, 
                                                    linewidth=1, edgecolor='#555555', facecolor='#A9A9A9', hatch='..', label='Gettata')
                        ax.add_patch(rect_get)
                        current_y += gettata_c
                        
                        # Materiale di copertura
                        rect_cop = patches.Rectangle((0, current_y), w_tr*2 + int_travett, materiale_c, 
                                                    linewidth=1, edgecolor='#8B0000', facecolor='#CD5C5C', hatch='\\\\', label='Copertura')
                        ax.add_patch(rect_cop)
                        current_y += materiale_c

                        # --- CONFIGURAZIONE ASSI ---
                        plt.xlim(-15, w_tr*2 + int_travett + 15)
                        plt.ylim(-intonaco_c - 5, current_y + 10)
                        plt.gca().set_aspect('equal', adjustable='box')
                        plt.axis('off') # Nascondiamo i numeri degli assi per un look più tecnico/pulito
                                
                        # Legenda posizionata fuori
                        ax.legend(loc='center left', bbox_to_anchor=(1, 0.5), fontsize='small', frameon=False)
                                
                        st.pyplot(fig1)

                if n_piano > 1:
                    with st.expander(f"SOLAIO INTERPIANO"):
                        col_a5 ,col_a6,col_a7,col_a8 = st.columns(4)
                        with col_a5:
                            pav_i = st.number_input(f"*Pavimento int. (cm)*", value=3,min_value=1, max_value=8, step=1)
                            gettata_i = st.number_input(f"*Gettata int. (cm)*", value=10,min_value=1, max_value=20,step=1)
                        with col_a6:
                            isot_i = st.number_input(f"*Isolante int. (cm)*", value=5,min_value=1, max_value=10,step=1)
                            assito_i = st.number_input(f"*Assito int. (cm)*", value=3,min_value=1,max_value=10,step=1)
                        with col_a7:
                            isolante_i = st.number_input(f"*Isolante interno (cm)*", value=10,min_value=1, max_value=40,step=1)
                            intonaco_i = st.number_input(f"*Intonaco int. (cm)*", value=1.0,min_value=0.4,max_value=4.0,step=0.2)
                        spess_tot_i = pav_i+isot_i+gettata_i+isolante_i+assito_i+intonaco_i
                        st.write(f"*Spessore totale pacchetto solaio*: **{spess_tot_i} cm**")
                        st.divider()
                               # Creazione della figura
                        fig2, ax = plt.subplots(figsize=(10, 6))
                        ax.set_title(f"Stratigrafia solaio")
                        # --- 1. STRATI SOTTO I TRAVETTI ---
                        # Intonaco (sotto i travetti)
                        rect_int = patches.Rectangle((0, -intonaco_c), w_tr*2 + int_travett , intonaco_i, 
                                                    linewidth=1, edgecolor='grey', facecolor='#EAEAEA', label='Intonaco')
                        ax.add_patch(rect_int)
                        # --- 2. TRAVETTI ---
                        rect1 = patches.Rectangle((0, 0), w_tr, h_tr, linewidth=2, edgecolor='#8B4513', facecolor='#A0522D', label='Travetti')
                        rect2 = patches.Rectangle((w_tr + int_travett, 0), w_tr, h_tr, linewidth=2, edgecolor='#8B4513', facecolor='#A0522D')
                        ax.add_patch(rect1)
                        ax.add_patch(rect2)
                        # --- 3. STRATI TRA I TRAVETTI ---
                        # Isolante (Giallo, riempie lo spazio dell'interasse)
                        if isolante_i > 0:
                            # Limitiamo l'altezza visiva dell'isolante all'altezza del travetto per coerenza grafica
                            h_iso_visi = min(isolante_i, h_tr) 
                            rect_isoi = patches.Rectangle((w_tr, 0), int_travett, h_iso_visi, 
                                                        linewidth=1, edgecolor='#CCCC00', facecolor='#FFFFE0', hatch='x', label='Isolante')
                            ax.add_patch(rect_isoi)
                        # --- 4. STRATI SOPRA I TRAVETTI ---
                        current_y = h_tr # Partiamo dalla cima del travetto
                        # Assito
                        rect_ass = patches.Rectangle((0, current_y), w_tr*2 + int_travett, assito_i, 
                                                    linewidth=1, edgecolor='#6F4E37', facecolor='#DEB887', hatch='/', label='Assito')
                        ax.add_patch(rect_ass)
                        current_y += assito_i
                        # Isolante termico
                        rect_isot = patches.Rectangle((0, current_y), w_tr*2 + int_travett, isot_i, 
                                                            linewidth=1, edgecolor='#FFB482', facecolor='#FFF3E0', hatch='x', label='Isolante termico')
                        ax.add_patch(rect_isot)
                        current_y += isot_c
                        # Gettata
                        rect_get = patches.Rectangle((0, current_y), w_tr*2 + int_travett, gettata_i, 
                                                    linewidth=1, edgecolor='#555555', facecolor='#A9A9A9', hatch='..', label='Gettata')
                        ax.add_patch(rect_get)
                        current_y += gettata_i
                        # Pavimento
                        rect_pav = patches.Rectangle((0, current_y), w_tr*2 + int_travett, pav_i, 
                                                    linewidth=1, edgecolor='#8B0000', facecolor='#CD5C5C', hatch='\\\\', label='Copertura')
                        ax.add_patch(rect_pav)
                        current_y += pav_i

                        # --- CONFIGURAZIONE ASSI ---
                        plt.xlim(-15, w_tr*2 + int_travett + 15)
                        plt.ylim(-intonaco_c - 5, current_y + 10)
                        plt.gca().set_aspect('equal', adjustable='box')
                        plt.axis('off') # Nascondiamo i numeri degli assi per un look più tecnico/pulito
                                
                        # Legenda posizionata fuori
                        ax.legend(loc='center left', bbox_to_anchor=(1, 0.5), fontsize='small', frameon=False)
                                
                        st.pyplot(fig2)

        with tab_b:
                with st.expander(f"SOLAIO DI COPERTURA"):
                    df_matcopertura = ["Coperture", "Lapidei", "Cementi"]
                    default_matcopertura=1
                    
                    col_b1 ,col_b2,col_b3= st.columns(3)
                    with col_b1:
                        materiale_copertura = st.selectbox("*Materiale di copertura*", options=df_matcopertura,index = default_matcopertura,key="mat_mat_i")
                        if materiale_copertura == "Coperture":
                            df_riferimento2 = df_coperture
                        if materiale_copertura == "Lapidei":
                            df_riferimento2 = df_lap
                        if materiale_copertura == "Cementi":
                            df_riferimento2 = df_cem
                        
                        lista_materiali2 = list(df_riferimento2.columns)
                        default_mat2 = lista_materiali2.index("Gres") if "Gres" in lista_materiali2 else 0
                        
                    with col_b2:
                        mat_copertura_c = st.selectbox("*Tipo di materiale*", options=df_riferimento2.columns, index=default_mat2, key ="tipo_mat_c")
                        list_gett_c = list(df_cem.columns)
                        def_a = list_gett_c.index("Cls armato (e/o pre-compresso)") if "Cls armato (e/o pre-compresso)" in list_gett_c else 0
                        materiale_gett_c = st.selectbox("*Gettata*", options=df_cem.columns,index=def_a, key="classe_gett")
                        materiale_guaina_c = st.selectbox("*Guaina impermeabile*", list(df_imp.columns), key="mat_imp_c")
                        materiale_iso_c = st.selectbox("*Isolante temrmico*", list(df_iso.columns), key="mat_iso_c")
                        list_mass_c = list(df_cem.columns)
                        def_e = list_mass_c.index("cls leggeri") if "cls leggeri" in list_mass_c else 0
                        materiale_mass_c = st.selectbox("*Massetto*", options=df_cem.columns,index=def_e, key="mat_mass_c")
                        materiale_ass_c = st.selectbox("*Assito*",list(df_leg.columns), key="mat_ass_c")
                        materiale_isol_c = st.selectbox("*Isolante*",list(df_iso.columns), key="mat_isol_c")
                        list_int_c =list(df_cem.columns)
                        def_int =list_int_c.index("Intonaco") if "Intonaco" in list_int_c else 0
                        materiale_int_c = st.selectbox("*Intonaco*", options=df_cem.columns,index=def_int, key="mat_int_c")
                        

                        
                    with col_b3:
                        st.write(f"*Carico caratteristico*")
                        if materiale_copertura == "Cementi":
                            q_copertura = df_cem.loc["Carico",mat_copertura_c]
                        if materiale_copertura == "Lapidei":
                            q_copertura = df_lap.loc["Carico",mat_copertura_c]
                        if materiale_copertura == "Coperture":
                            q_copertura = df_coperture.loc["Carico",mat_copertura_c]
                        q_materiale_gett_c = df_cem.loc["Carico",materiale_gett_c]
                        q_guaina_c = df_imp.loc["Carico",materiale_guaina_c]
                        q_isot_c = df_iso.loc["Carico",materiale_iso_c]
                        q_mass_c = df_cem.loc["Carico",materiale_mass_c]
                        q_ass_c = df_leg.loc["Carico",materiale_ass_c]
                        q_isol_c = df_iso.loc["Carico",materiale_isol_c]
                        q_int_c = df_cem.loc["Carico",materiale_int_c]
                        
                        st.write(f"***{q_copertura} (kN/m²)***")
                        st.write("")
                        st.write("")
                        st.write(f"***{q_materiale_gett_c} (kN/m³)***")
                        st.write("")
                        st.write("")
                        st.write("")
                        st.write(f"***{q_guaina_c} (kN/m²)***")
                        st.write("")
                        st.write("")
                        st.write("")
                        st.write(f"***{q_isot_c} (kN/m³)***")
                        st.write("")
                        st.write("")
                        st.write(f"***{q_mass_c} (kN/m³)***")
                        st.write("")
                        st.write("")
                        st.write("")
                        st.write(f"***{q_ass_c} (kN/m³)***")
                        st.write("")
                        st.write("")
                        st.write("")
                        st.write(f"***{q_isol_c} (kN/m³)***")
                        st.write("")
                        st.write("")
                        st.write(f"***{q_int_c} (kN/m³)***")
                if n_piano > 1:
                    with st.expander(f"SOLAIO INTERPIANO"):
                            col_b4 ,col_b5,col_b6= st.columns(3)
                            with col_b4:
                                cat_pavimento = ["Cementizi", "Lapidei", "Parquet"]
                                default_3 = 1

                                materiale_pav_i = st.selectbox("*Pavimento inter.*", options=cat_pavimento,index = default_3, key="mat_pavimento_i")
                                if materiale_pav_i == "Cementizi":
                                    df_riferimento = df_cem
                                elif materiale_pav_i == "Lapidei":
                                    df_riferimento = df_lap
                                else:
                                    df_riferimento = df_par
                                lista_materiali1 = list(df_riferimento.columns)
                                default_mat = lista_materiali1.index("Gres") if "Gres" in lista_materiali1 else 0
                                

                                
                            with col_b5:
                                mat_pavimento_i = st.selectbox("*Tipo di pavimento*", options=df_riferimento.columns, index=default_mat, key ="tipo_pav_i")
                                list_gett_i = list(df_cem.columns)
                                def_ai = list_gett_i.index("Cls armato (e/o pre-compresso)") if "Cls armato (e/o pre-compresso)" in list_gett_i else 0
                                materiale_gett_i = st.selectbox("*Gettata int.*", options=df_cem.columns,index=def_ai, key="classe_gett_i")
                                materiale_iso_i = st.selectbox("*Isolante termico int.*", list(df_iso.columns), key="mat_iso_i")
                                
                                materiale_ass_i = st.selectbox("*Assito int.*",list(df_leg.columns), key="mat_ass_i")
                                materiale_isol_i = st.selectbox("*Isolante int.*",list(df_iso.columns), key="mat_isol_i")
                                list_int_i =list(df_cem.columns)
                                def_inti =list_int_i.index("Intonaco") if "Intonaco" in list_int_i else 0
                                materiale_int_i = st.selectbox("*Intonaco int.*", options=df_cem.columns,index=def_inti, key="mat_int_i")
                                

                                
                            with col_b6:
                                st.write(f"*Carico caratteristico*")
                                if materiale_pav_i == "Cementizi":
                                    q_pav = df_cem.loc["Carico",mat_pavimento_i]
                                if materiale_pav_i == "Lapidei":
                                    q_pav = df_lap.loc["Carico",mat_pavimento_i]
                                if materiale_pav_i == "Parquet":
                                    q_pav = df_par.loc["Carico",mat_pavimento_i]
                                q_materiale_gett_i = df_cem.loc["Carico",materiale_gett_i]
                                q_isot_i = df_iso.loc["Carico",materiale_iso_i]
                                q_ass_i = df_leg.loc["Carico",materiale_ass_i]
                                q_isol_i = df_iso.loc["Carico",materiale_isol_i]
                                q_int_i = df_cem.loc["Carico",materiale_int_i]
                                
                                st.write(f"***{q_pav} (kN/m³)***")
                                st.write("")
                                st.write("")
                                st.write(f"***{q_materiale_gett_i} (kN/m³)***")
                                st.write("")
                                st.write("")
                                st.write("")
                                st.write(f"***{q_isot_i} (kN/m³)***")
                                st.write("")
                                st.write("")
                                st.write("")
                                st.write(f"***{q_ass_i} (kN/m³)***")
                                st.write("")
                                st.write("")
                                st.write("")
                                st.write(f"***{q_isol_i} (kN/m³)***")
                                st.write("")
                                st.write("")
                                st.write(f"***{q_int_i} (kN/m³)***")

        with tab_c:
                with st.expander(f"PACCHETTO SOLAIO DI COPERTURA"):
                    qlin_copertura = q_copertura
                    qlin_gett_c = q_materiale_gett_c *(gettata_c/100)
                    qlin_guaina_c = q_guaina_c *(guaina_c)
                    qlin_isolt_c = q_isol_c *(isot_c/100)
                    qlin_mass_c = q_mass_c *(massetto_c/100)
                    qlin_ass_c = q_ass_c *(assito_c/100)
                    qlin_isol_c = q_isol_c *(isolante_c/100)
                    qlin_int_c = q_int_c *(intonaco_c/100)
                    SLUcop_c = qlin_copertura*1.3
                    SLUgett_c = qlin_gett_c*1.3
                    SLUguaina_c = qlin_guaina_c*1.3
                    SLUisolt_c =qlin_isolt_c *1.3
                    SLUmass_c = qlin_mass_c *1.3
                    SLUass_c = qlin_ass_c*1.5
                    SLUisol_c = qlin_isol_c*1.3
                    SLUint_c = qlin_int_c*1.3

                    col_c1 ,col_c2,col_c3,col_c4 = st.columns(4)
                    with col_c1:
                        st.write(f"**ELEMENTO**")
                        st.write("")
                        st.write(f"*Copertura*")
                        st.write(f"*Gettata*")
                        st.write(f"*Guaina*")
                        st.write(f"*Isolante termico*")
                        st.write(f"*Massetto*")
                        st.write(f"*Assito*")
                        st.write(f"*Isolante interno*")
                        st.write(f"*Intonaco*")    
                    with col_c2:
                        st.write(f"**CARICO**")
                        st.write("")
                        st.write(f"***{qlin_copertura:.2f} kN/m²***")
                        st.write(f"***{qlin_gett_c:.2f} kN/m²***")
                        st.write(f"***{qlin_guaina_c:.2f} kN/m²***")
                        st.write(f"***{qlin_isolt_c:.2f} kN/m²***")
                        st.write(f"***{qlin_mass_c:.2f} kN/m²***")
                        st.write(f"***{qlin_ass_c:.2f} kN/m²***")
                        st.write(f"***{qlin_isol_c:.2f} kN/m²***")
                        st.write(f"***{qlin_int_c:.2f} kN/m²***")
                    with col_c3:
                        st.write(f"**CARICO SLU**")
                        st.write("")
                        st.write(f"***{SLUcop_c:.2f} kN/m²***")
                        st.write(f"***{SLUgett_c:.2f} kN/m²***")
                        st.write(f"***{SLUguaina_c:.2f} kN/m²***")
                        st.write(f"***{SLUisolt_c:.2f} kN/m²***")
                        st.write(f"***{SLUmass_c:.2f} kN/m²***")
                        st.write(f"***{SLUass_c:.2f} kN/m²***")
                        st.write(f"***{SLUisol_c:.2f} kN/m²***")
                        st.write(f"***{SLUint_c:.2f} kN/m²***")

                        qSLU_c = SLUcop_c+ SLUgett_c+SLUguaina_c+SLUisolt_c+SLUmass_c+SLUass_c+SLUisol_c+SLUint_c
                    with col_c4:
                        st.write(f"**CARICO TOTALE SLU**")
                        st.write("")
                        st.subheader(f"{qSLU_c:.2f} kN/m²")
                        st.warning(f"⚠️  *I carico è riferito al solo pacchetto solaio; non è considerato il peso del travetto.*")
                    
                        

                if n_piano > 1:
                    with st.expander(f"PACCHETTO SOLAIO INTERPIANO"):
                        qlin_copertura1 = q_pav
                        qlin_gett_i = q_materiale_gett_i *(gettata_i/100)
                        qlin_isolt_i = q_isol_i *(isot_i/100)
                        qlin_ass_i = q_ass_i *(assito_i/100)
                        qlin_isol_i = q_isol_i *(isolante_i/100)
                        qlin_int_i = q_int_i *(intonaco_i/100)
                        SLUpav = qlin_copertura1*1.3
                        SLUgett_i = qlin_gett_i*1.3
                        SLUisolt_i =qlin_isolt_i *1.3
                        SLUass_i = qlin_ass_i*1.5
                        SLUisol_i = qlin_isol_i*1.3
                        SLUint_i = qlin_int_i*1.3

                        col_c5 ,col_c6,col_c7,col_c8 = st.columns(4)
                        with col_c5:
                            st.write(f"**ELEMENTO**")
                            st.write("")
                            st.write(f"*Pavimento*")
                            st.write(f"*Gettata*")
                            st.write(f"*Isolante termico*")
                            st.write(f"*Assito*")
                            st.write(f"*Isolante interno*")
                            st.write(f"*Intonaco*")    
                        with col_c6:
                            st.write(f"**CARICO**")
                            st.write("")
                            st.write(f"***{qlin_copertura1:.2f} kN/m²***")
                            st.write(f"***{qlin_gett_i:.2f} kN/m²***")
                            st.write(f"***{qlin_isolt_i:.2f} kN/m²***")
                            st.write(f"***{qlin_ass_i:.2f} kN/m²***")
                            st.write(f"***{qlin_isol_i:.2f} kN/m²***")
                            st.write(f"***{qlin_int_i:.2f} kN/m²***")
                        with col_c7:
                            st.write(f"**CARICO SLU**")
                            st.write("")
                            st.write(f"***{SLUpav:.2f} kN/m²***")
                            st.write(f"***{SLUgett_i:.2f} kN/m²***")
                            st.write(f"***{SLUisolt_i:.2f} kN/m²***")
                            st.write(f"***{SLUass_i:.2f} kN/m²***")
                            st.write(f"***{SLUisol_i:.2f} kN/m²***")
                            st.write(f"***{SLUint_i:.2f} kN/m²***")   
                        with col_c8:
                            if n_piano > 1: 
                                qSLU_i = SLUpav+ SLUgett_i+SLUisolt_i+SLUass_i+SLUisol_i+SLUint_i
                            else:
                                qSLU_i = 0.0     
                            st.write(f"**CARICO TOTALE SLU**")
                            st.write("")
                            st.subheader(f"{qSLU_i:.2f} kN/m²")
                            st.warning(f"⚠️  *I carico è riferito al solo pacchetto solaio; non è considerato il peso del travetto.*")
                            qsolSLUtotale_c =qSLU_c + qSLU_i
                if n_piano > 1:
                    qsolaioSLUtotale_c =qsolSLUtotale_c
                else:
                    qsolaioSLUtotale_c = qSLU_c
                st.write(f"*Totale carichi solaio SLU*: ***{qsolaioSLUtotale_c:.2f} kN/m²***")
                if n_piano > 1:
                    qper_c =SLUass_c + SLUass_i
                else:
                    qper_c =SLUass_c
                st.write(f"*Totale carichi Permanenti SLU*: ***{qper_c:.2f} kN/m²***")
                q_nonper_c =SLUcop_c+ SLUgett_c+SLUguaina_c+SLUisolt_c+SLUmass_c+SLUisol_c+SLUint_c
                if n_piano > 1:
                    q_nonper_i = qSLU_i = SLUpav+ SLUgett_i+SLUisolt_i+SLUisol_i+SLUint_i
                else:
                    q_nonper_i = 0.0
                q_nonper_tot = q_nonper_c + (q_nonper_i*(n_piano - 1))
                st.write(f"*Totale carichi Non Permanenti SLU*: ***{q_nonper_tot:.2f} kN/m²***")
                                
                            
with st.expander(f"📏 ***TRAVI***"):
    tab_d1, tab_d2, tab_d3, tab_d4 = st.tabs(["DIMENSIONI","CARICHI", "SOLLECITAZIONI & VERIFICA", "DIAGRAMMI"])
    with tab_d1:
        with st.expander(f"SOLAIO DI COPERTURA"):
                col_d1 ,col_d2,col_d3 = st.columns([1,1,2])
                with col_d1:
                    st.write(f"**Travetti**")
                    b_travetto = st.number_input(f"*Base travetti (cm)*", value=12, min_value = 1, max_value = 30, step=1)
                    h_travetto = st.number_input(f"*Altezza travetti (cm)*", value=20, min_value = 1, max_value = 60, step=1)
                with col_d2:
                    st.write(f"**Travi**")
                    b_trave = st.number_input(f"*Base travi (cm)*", value=22, min_value = 1, max_value = 60, step=1)
                    h_trave = st.number_input(f"*Altezza travi (cm)*", value=45, min_value = 1, max_value = 120, step=1)
                with col_d3:
                    h_min_tt= l_max_cm /25
                    h_min_tr= l_max_cm /18
                    b_min_tr= h_min_tr /2
                    h_min_trsb= l_max_cm /10
                    st.write(f"**Dimensioni minime da NTC 2018**")
                    st.write(f"*Altezza travetti*: **{h_min_tt:.2f} cm**")
                    st.write(f"*Altezza travi*: **{h_min_tr:.2f} cm**")
                    st.write(f"*Base travi*: **{b_min_tr:.2f} cm**")
                    st.write(f"*Altezza travi sbalzo*: **{h_min_trsb:.2f} cm**")
        if n_piano > 1:
            with st.expander(f"SOLAIO INTERPIANO"):
                col_d4 ,col_d5,col_d6 = st.columns([1,1,2])
                with col_d4:
                    st.write(f"**Travetti**")
                    b_travettoi = st.number_input(f"*Base travetti int. (cm)*", value=12, min_value = 1, max_value = 30, step=1)
                    h_travettoi = st.number_input(f"*Altezza travetti int. (cm)*", value=20, min_value = 1, max_value = 60, step=1)
                with col_d5:
                    st.write(f"**Travi**")
                    b_travei = st.number_input(f"*Base travi int. (cm)*", value=22, min_value = 1, max_value = 60, step=1)
                    h_travei = st.number_input(f"*Altezza travi int. (cm)*", value=45, min_value = 1, max_value = 120, step=1)
                with col_d6:
                    hi_min_tt= l_max_cm /25
                    hi_min_tr= l_max_cm /18
                    bi_min_tr= hi_min_tr /2
                    hi_min_trsb= l_max_cm /10
                    st.write(f"**Dimensioni minime da NTC 2018**")
                    st.write(f"*Altezza travetti*: **{hi_min_tt:.2f} cm**")
                    st.write(f"*Altezza travi*: **{hi_min_tr:.2f} cm**")
                    st.write(f"*Base travi*: **{bi_min_tr:.2f} cm**")
                    st.write(f"*Altezza travi sbalzo*: **{hi_min_trsb:.2f} cm**")
                    
    with tab_d2:
        with st.expander(f"TRAVI COPERTURA"):
                q_zona = df_zona.loc["Carico",scelta_zona]
                q_zona_SLU = q_zona * 1.3
                p_travetto_c = ((b_travetto/100) * (h_travetto/100)*p_medio)*1.5*2 #2 travetti al m^2
                p_trave_c = ((b_trave/100) * (h_trave/100)*p_medio)*1.5
                carico_perm_SLU_c = SLUass_c
                carico_nonperm_SLU_c = SLUcop_c+ SLUgett_c+SLUguaina_c+SLUisolt_c+SLUmass_c+SLUisol_c+SLUint_c
                q_1_totale_c = carico_perm_SLU_c + carico_nonperm_SLU_c+q_zona_SLU
                q_lin_totale_c = (q_1_totale_c * (int_travett/100))+p_travetto_c+p_trave_c
                
                
                col_e1 ,col_e2,col_e3 = st.columns([2,1,1])
                with col_e1:
                    st.write(f"*Carico neve SLU*: ***{q_zona_SLU:.2f} kN/m***")
                    st.write(f"*Peso travetti SLU*: ***{p_travetto_c:.2f} kN/m***")
                    st.write(f"*Peso travi SLU*: ***{p_trave_c:.2f} kN/m***")
                    st.write(f"*Carichi totali lineari*: ***{q_lin_totale_c:.2f} kN/m***")
        if n_piano>1:
            with st.expander(f"TRAVI INTERPIANO"):
                q_amb=df_amb.loc["Carico", scelta_amb]
                q_amb_SLU = q_amb * 1.3
                p_travetto_i = ((b_travettoi/100) * (h_travettoi/100)*p_medio)*1.5*2 #2 travetti al m^2
                p_trave_i = ((b_travei/100) * (h_travei/100)*p_medio)*1.5
                carico_perm_SLU_i = SLUass_i
                carico_nonperm_SLU_i = SLUpav+ SLUgett_i+SLUisolt_i+SLUisol_i+SLUint_i
                q_1_totale_i = carico_perm_SLU_i + carico_nonperm_SLU_i+q_amb_SLU
                q_lin_totale_i = (q_1_totale_i * (int_travett/100))+p_travetto_i+p_trave_i
                
                
                col_e1 ,col_e2,col_e3 = st.columns([2,1,1])
                with col_e1:
                    st.write(f"*Carico Variabile SLU*: ***{q_amb_SLU:.2f} kN/m***")
                    st.write(f"*Peso travetti SLU*: ***{p_travetto_i:.2f} kN/m***")
                    st.write(f"*Peso travi SLU*: ***{p_trave_i:.2f} kN/m***")
                    st.write(f"*Carichi totali lineari*: ***{q_lin_totale_i:.2f} kN/m***")

    with tab_d3:
        with st.expander(f"COPERTURA"):
            with st.expander(f"FLESSIONE"):
                mom_max_c = (q_lin_totale_c * ((l_max_cm/100)**2))/8
                mom_in_travetti_c = ((b_travetto*10) * ((h_travetto*10)**3))/12
                res_fle_travetti_c = ((b_travetto*10) * ((h_travetto*10)**2))/6
                res_fmd_c = (scelta_modif * f_mk)/1.45
                res_sigma_c = ((mom_max_c * 1000000) / res_fle_travetti_c)
                sfrutt_travett_c = (res_sigma_c / res_fmd_c)*100
                col_dd, col_ddd =st.columns(2)
                with col_dd:
                    st.write(f"**Momento massimo**: ***{mom_max_c:.2f} kNm***")
                with col_ddd:
                    st.write(f"**Tensione massima**: ***{res_fmd_c:.2f} N/mm²***")
                    
                mom_in_trave_c = ((b_trave*10) * ((h_trave*10)**3))/12
                res_fle_trave_c = ((b_trave*10) * ((h_trave*10)**2))/6
                res_sigmatr_c = (mom_max_c * 1000000) / res_fle_trave_c
                sfrutt_trave_c = (res_sigmatr_c  / res_fmd_c)*100
                        
                col_dtre, col_dquattro =st.columns(2)
                        
                with col_dtre:
                            st.write(f"*Momento di inerzia*: ***{mom_in_trave_c:.0f}  $mm^4$***")
                            st.write(f"*Resistenza a flessione*: ***{res_fle_trave_c:.0f}  $mm^3$***")
                            st.write(f"*Tensione agente*: ***{res_sigmatr_c:.2f} N/mm²***")
                            st.write(f"*Percentuale d'uso*: ***{sfrutt_trave_c:.2f} %***")
                            percentuale2_c = max(0.0, min(sfrutt_trave_c / 100, 1.0))
                            st.progress(percentuale2_c)
                            if sfrutt_trave_c <=95:
                                st.success(f"*La verifica a flessione è soddisfatta.*")
                            if 95 < sfrutt_trave_c <=100:
                                st.warning(f"⚠ *Valori vicino al limite.*")
                            if 100 < sfrutt_trave_c <=102:
                                st.warning(f"⚠⚠ *Valori oltre il limite, ma entro un range del 2%.*")
                            if sfrutt_trave_c > 102:
                                st.error(f"🚨 **ERRORE : Oltre il limite.**")
                                               
                with col_dquattro:
                            # --- Codice per Grafico a Colonne Verticali ---
                            fig3, ax = plt.subplots(figsize=(5, 5)) # Formato più quadrato per colonne verticali
                            # Dati
                            categorie = ['Agente\n(σ_md)', 'Resistenza\n(f_md)']
                            valori = [res_sigmatr_c, res_fmd_c]
                            # Colore dinamico: rosso se supera la resistenza, blu se ok
                            colori = ['#EF5350' if sfrutt_trave_c > 100 else '#1E88E5', '#43A047']
                            # Creazione barre verticali
                            bars = ax.bar(categorie, valori, color=colori, width=0.6)
                            # Aggiunta etichette sopra le colonne
                            ax.bar_label(bars, fmt='%.2f', padding=3, fontweight='bold')
                            # Personalizzazione estetica
                            ax.set_ylabel("N/mm²", fontsize=10)
                            ax.set_title(f"Verifica Flessione: {sfrutt_trave_c:.2f}%", fontsize=12, pad=15)
                            # Rimuovi bordi inutili per pulizia
                            ax.spines['top'].set_visible(False)
                            ax.spines['right'].set_visible(False)
                            # Linea di riferimento sulla resistenza per vedere il "tetto"
                            ax.axhline(y=res_fmd_c, color='gray', linestyle='--', alpha=0.5, label="Limite")
                            st.pyplot(fig3)
            with st.expander(f"TAGLIO"):
                    res_fvd_c = (scelta_modif * f_vk) / 1.45
                    tau_max_c =(q_lin_totale_c*(l_max_cm/100))/2
                    tau_agente_c = 1.5*((tau_max_c*1000)/((b_trave*10)*(h_trave*10)))
                    rapp_tau_c = (tau_agente_c/res_fvd_c)*100
                    col_dcinque, col_dsei =st.columns(2)
                    with col_dcinque:
                            st.write(f"*Resistenza taglio*: ***{res_fvd_c:.2f}  kN***")
                            st.write(f"*Tensione tangenziale*: ***{tau_max_c:.2f}  kN***")
                            st.write(f"*Resisnteza di progetto*: ***{tau_agente_c:.2f}  N/mm²***")
                            st.write(f"*Percentuale d'uso*: ***{rapp_tau_c:.2f} %***")
                            percentuale3_c = max(0.0, min(rapp_tau_c / 100, 1.0))
                            st.progress(percentuale3_c)
                            if rapp_tau_c <=95:
                                st.success(f"*La verifica a taglio è soddisfatta.*")
                            if 95 < rapp_tau_c <=100:
                                st.warning(f"⚠ *Valori vicino al limite.*")
                            if 100 < rapp_tau_c <=102:
                                st.warning(f"⚠⚠ *Valori oltre il limite, ma entro un range del 2%.*")
                            if rapp_tau_c > 102:
                                st.error(f"🚨 **ERRORE : Oltre il limite.**")

                    with col_dsei:
                        fig4, ax_v = plt.subplots(figsize=(4, 5))
                        
                        categorie = ['Agente\n(τ_vd)', 'Limite\n(f_vd)']
                        valori = [tau_agente_c, res_fvd_c]
                        colori = ['#FF4B4B' if rapp_tau_c > 100 else '#1C83E1', '#28A745']
                        
                        bars = ax_v.bar(categorie, valori, color=colori, width=0.5)
                        ax_v.bar_label(bars, fmt='%.2f', padding=3, fontweight='bold')
                        
                        ax_v.set_ylabel("N/mm²")
                        ax_v.set_title("Verifica a Taglio")
                        ax_v.spines['top'].set_visible(False)
                        ax_v.spines['right'].set_visible(False)
                        
                        # Linea orizzontale del limite
                        ax_v.axhline(y=res_fvd_c, color='red', linestyle='--', alpha=0.3)
                        
                        st.pyplot(fig4)
                
                     

        
               
            with st.expander(f"DEFORMABILITA' SLE"):
                col_dsette, col_dotto =st.columns(2)
                with col_dsette:
                    df_sic_SLE_c = pd.DataFrame(data_coefsic)
                    coeff_sic_c = df_sic_SLE_c[scelta_sic].values[0]
                    freccia_amm_c = (l_max_cm * 10)/300
                    num_freccia_ist_c = ((l_max_cm * 10)**4)*5*(q_lin_totale_c/1000)
                    den_freccia_ist_c =384*e_mean * (mom_in_trave_c)
                    freccia_ist_c =num_freccia_ist_c/den_freccia_ist_c
                    q_per_deformab_c =freccia_ist_c*((((carico_perm_SLU_c/1.3)* (int_travett/100))+p_travetto_c+p_trave_c)/q_lin_totale_c)
                    def_eff_c = freccia_ist_c+(coeff_sic_c*q_per_deformab_c)
                    rapp_usodef_c=(def_eff_c/freccia_amm_c)*100
                    st.write(f"*Deformablitità max*: ***{freccia_amm_c:.2f}  mm***")
                    st.write(f"*Freccia ist.*: ***{freccia_ist_c:.2f}  mm***")
                    st.write(f"*Deformabilità agente*: ***{def_eff_c:.2f}  mm***")
                    st.write(f"*Percentuale d'uso*: ***{rapp_usodef_c:.2f} %***")
                    percentuale4_c = max(0.0, min(rapp_usodef_c / 100, 1.0))
                    st.progress(percentuale4_c)
                    if rapp_usodef_c <=95:
                                st.success(f"*La verifica della deformabilità è soddisfatta.*")
                    if 95 < rapp_usodef_c <=100:
                                st.warning(f"⚠ *Valori vicino al limite.*")
                    if 100 < rapp_usodef_c <=102:
                                st.warning(f"⚠⚠ *Valori oltre il limite, ma entro un range del 2%.*")
                    if rapp_usodef_c > 102:
                                st.error(f"🚨 **ERRORE : Oltre il limite.**")

                with col_dotto:
                    fig5, ax = plt.subplots(figsize=(4, 5))
                    categorie = ['Agente', 'Limite']
                    valori = [def_eff_c, freccia_amm_c]
                    colori = ['#FF4B4B' if rapp_usodef_c > 100 else '#1C83E1', '#28A745']
                    
                    bars = ax.bar(categorie, valori, color=colori, width=0.5)
                    ax.bar_label(bars, fmt='%.2f', padding=3, fontweight='bold')
                    
                    ax.set_title("Verifica Deformabilità")
                    ax.set_ylabel("Spostamento (mm)")
                    ax.axhline(y=freccia_amm_c, color='red', linestyle='--', alpha=0.3)
                    ax.spines['top'].set_visible(False)
                    ax.spines['right'].set_visible(False)
                    
                    st.pyplot(fig5)
        if n_piano > 1:
                with st.expander(f"INTERPIANO"):
                    with st.expander(f"FLESSIONE"):
                        mom_max_i = (q_lin_totale_i * ((l_max_cm/100)**2))/8
                        mom_in_travetti_i = ((b_travettoi*10) * ((h_travettoi*10)**3))/12
                        res_fle_travetti_i = ((b_travettoi*10) * ((h_travettoi*10)**2))/6
                        res_fmd_i = (scelta_modif * f_mk)/1.45
                        res_sigma_i = ((mom_max_i * 1000000) / res_fle_travetti_i)
                        sfrutt_travett_i = (res_sigma_i / res_fmd_i)*100
                        col_ddi, col_dddii =st.columns(2)
                        with col_ddi:
                            st.write(f"**Momento massimo**: ***{mom_max_i:.2f} kNm***")
                        with col_dddii:
                            st.write(f"**Tensione massima**: ***{res_fmd_i:.2f} N/mm²***")
                            
                        mom_in_trave_i = ((b_travei*10) * ((h_travei*10)**3))/12
                        res_fle_trave_i = ((b_travei*10) * ((h_travei*10)**2))/6
                        res_sigmatr_i = (mom_max_i * 1000000) / res_fle_trave_i
                        sfrutt_trave_i = (res_sigmatr_i  / res_fmd_i)*100
                                
                        col_dtrei, col_dquattroi =st.columns(2)
                                
                        with col_dtrei:
                            st.write(f"*Momento di inerzia*: ***{mom_in_trave_i:.0f}  $mm^4$***")
                            st.write(f"*Resistenza a flessione*: ***{res_fle_trave_i:.0f}  $mm^3$***")
                            st.write(f"*Tensione agente*: ***{res_sigmatr_i:.2f} N/mm²***")
                            st.write(f"*Percentuale d'uso*: ***{sfrutt_trave_i:.2f} %***")
                            percentuale2_i = max(0.0, min(sfrutt_trave_i / 100, 1.0))
                            st.progress(percentuale2_i)
                            if sfrutt_trave_i <=95:
                                st.success(f"*La verifica a flessione è soddisfatta.*")
                            if 95 < sfrutt_trave_i <=100:
                                st.warning(f"⚠ *Valori vicino al limite.*")
                            if 100 < sfrutt_trave_i <=102:
                                st.warning(f"⚠⚠ *Valori oltre il limite, ma entro un range del 2%.*")
                            if sfrutt_trave_i > 102:
                                st.error(f"🚨 **ERRORE : Oltre il limite.**")
                                               
                        with col_dquattroi:
                            # --- Codice per Grafico a Colonne Verticali ---
                            fig3i, ax = plt.subplots(figsize=(5, 5)) # Formato più quadrato per colonne verticali
                            # Dati
                            categorie = ['Agente\n(σ_md)', 'Resistenza\n(f_md)']
                            valori = [res_sigmatr_i, res_fmd_i]
                            # Colore dinamico: rosso se supera la resistenza, blu se ok
                            colori = ['#EF5350' if sfrutt_trave_i > 100 else '#1E88E5', '#43A047']
                            # Creazione barre verticali
                            bars = ax.bar(categorie, valori, color=colori, width=0.6)
                            # Aggiunta etichette sopra le colonne
                            ax.bar_label(bars, fmt='%.2f', padding=3, fontweight='bold')
                            # Personalizzazione estetica
                            ax.set_ylabel("N/mm²", fontsize=10)
                            ax.set_title(f"Verifica Flessione: {sfrutt_trave_i:.2f}%", fontsize=12, pad=15)
                            # Rimuovi bordi inutili per pulizia
                            ax.spines['top'].set_visible(False)
                            ax.spines['right'].set_visible(False)
                            # Linea di riferimento sulla resistenza per vedere il "tetto"
                            ax.axhline(y=res_fmd_i, color='gray', linestyle='--', alpha=0.5, label="Limite")
                            st.pyplot(fig3i)
                            
                    with st.expander(f"TAGLIO"):
                            res_fvd_i = (scelta_modif * f_vk) / 1.45
                            tau_max_i =(q_lin_totale_i*(l_max_cm/100))/2
                            tau_agente_i = 1.5*((tau_max_i*1000)/((b_travei*10)*(h_travei*10)))
                            rapp_tau_i = (tau_agente_i/res_fvd_i)*100
                            col_dcinquei, col_dseii =st.columns(2)
                            with col_dcinquei:
                                    st.write(f"*Resistenza taglio*: ***{res_fvd_i:.2f}  kN***")
                                    st.write(f"*Tensione tangenziale*: ***{tau_max_i:.2f}  kN***")
                                    st.write(f"*Resisnteza di progetto*: ***{tau_agente_i:.2f}  N/mm²***")
                                    st.write(f"*Percentuale d'uso*: ***{rapp_tau_i:.2f} %***")
                                    percentuale3_i = max(0.0, min(rapp_tau_i / 100, 1.0))
                                    st.progress(percentuale3_i)
                                    if rapp_tau_i <=95:
                                        st.success(f"*La verifica a taglio è soddisfatta.*")
                                    if 95 < rapp_tau_i <=100:
                                        st.warning(f"⚠ *Valori vicino al limite.*")
                                    if 100 < rapp_tau_i <=102:
                                        st.warning(f"⚠⚠ *Valori oltre il limite, ma entro un range del 2%.*")
                                    if rapp_tau_i > 102:
                                        st.error(f"🚨 **ERRORE : Oltre il limite.**")

                            with col_dseii:
                                fig4i, ax_v = plt.subplots(figsize=(4, 5))
                                
                                categorie = ['Agente\n(τ_vd)', 'Limite\n(f_vd)']
                                valori = [tau_agente_i, res_fvd_i]
                                colori = ['#FF4B4B' if rapp_tau_i > 100 else '#1C83E1', '#28A745']
                                
                                bars = ax_v.bar(categorie, valori, color=colori, width=0.5)
                                ax_v.bar_label(bars, fmt='%.2f', padding=3, fontweight='bold')
                                
                                ax_v.set_ylabel("N/mm²")
                                ax_v.set_title("Verifica a Taglio")
                                ax_v.spines['top'].set_visible(False)
                                ax_v.spines['right'].set_visible(False)
                                
                                # Linea orizzontale del limite
                                ax_v.axhline(y=res_fvd_i, color='red', linestyle='--', alpha=0.3)
                                
                                st.pyplot(fig4i)
                        
                    with st.expander(f"DEFORMABILITA' SLE"):
                        col_dsettei, col_dottoi =st.columns(2)
                        with col_dsettei:
                            df_sic_SLE_i = pd.DataFrame(data_coefsic)
                            coeff_sic_i = df_sic_SLE_i[scelta_sic].values[0]
                            freccia_amm_i = (l_max_cm * 10)/300
                            num_freccia_ist_i = ((l_max_cm * 10)**4)*5*(q_lin_totale_i/1000)
                            den_freccia_ist_i =384*e_mean * (mom_in_trave_i)
                            freccia_ist_i =num_freccia_ist_i/den_freccia_ist_i
                            q_per_deformab_i =freccia_ist_i*((((carico_perm_SLU_i/1.3)* (int_travett/100))+p_travetto_i+p_trave_i)/q_lin_totale_i)
                            def_eff_i = freccia_ist_i+(coeff_sic_i*q_per_deformab_i)
                            rapp_usodef_i=(def_eff_i/freccia_amm_i)*100
                            st.write(f"*Deformablitità max*: ***{freccia_amm_i:.2f}  mm***")
                            st.write(f"*Freccia ist.*: ***{freccia_ist_i:.2f}  mm***")
                            st.write(f"*Deformabilità agente*: ***{def_eff_i:.2f}  mm***")
                            st.write(f"*Percentuale d'uso*: ***{rapp_usodef_i:.2f} %***")
                            percentuale4_i = max(0.0, min(rapp_usodef_i / 100, 1.0))
                            st.progress(percentuale4_i)
                            if rapp_usodef_i <=95:
                                        st.success(f"*La verifica della deformabilità è soddisfatta.*")
                            if 95 < rapp_usodef_i <=100:
                                        st.warning(f"⚠ *Valori vicino al limite.*")
                            if 100 < rapp_usodef_i <=102:
                                        st.warning(f"⚠⚠ *Valori oltre il limite, ma entro un range del 2%.*")
                            if rapp_usodef_i > 102:
                                        st.error(f"🚨 **ERRORE : Oltre il limite.**")

                        with col_dottoi:
                            fig5i, ax = plt.subplots(figsize=(4, 5))
                            categorie = ['Agente', 'Limite']
                            valori = [def_eff_i, freccia_amm_i]
                            colori = ['#FF4B4B' if rapp_usodef_i > 100 else '#1C83E1', '#28A745']
                            
                            bars = ax.bar(categorie, valori, color=colori, width=0.5)
                            ax.bar_label(bars, fmt='%.2f', padding=3, fontweight='bold')
                            
                            ax.set_title("Verifica Deformabilità")
                            ax.set_ylabel("Spostamento (mm)")
                            ax.axhline(y=freccia_amm_i, color='red', linestyle='--', alpha=0.3)
                            ax.spines['top'].set_visible(False)
                            ax.spines['right'].set_visible(False)
                            
                            st.pyplot(fig5i)
        
        if sfrutt_trave_c <=95:
            col_led1_c = "🟩" if sfrutt_trave_c <= 95 else "🟥"
        if rapp_tau_c <=95:
            col_led2_c = "🟩" if rapp_tau_c <= 95 else "🟥"
        if rapp_usodef_c <=95:
            col_led3_c = "🟩" if rapp_usodef_c <= 95 else "🟥"
        st.write(f"***VERIFICA COPERTURA***: *Flessione*  {col_led1_c}     *Taglio* {col_led2_c}     *Deformabilità* {col_led3_c} ")
        if n_piano >1:
                if sfrutt_trave_i <=95:
                    col_led1_i = "🟩"if sfrutt_trave_i <= 95 else "🟥"
                if rapp_tau_i <=95:
                    col_led2_i = "🟩" if rapp_tau_i <= 95 else "🟥"
                if rapp_usodef_i <=95:
                    col_led3_i = "🟩" if rapp_usodef_i <= 95 else "🟥"
                st.write(f"***VERIFICA INTERPIANO***: *Flessione*  {col_led1_i}     *Taglio* {col_led2_i}     *Deformabilità* {col_led3_i} ")

    with tab_d4:
        with st.expander(f"COPERTURA"):
                # Definizione asse x (lunghezza trave in metri)
                L_m = l_max_cm /100
                x = np.linspace(0, L_m, 100)
                # Carico lineare (kN/m)
                q = q_lin_totale_c 
                # 1. Calcolo Sollecitazioni
                # Taglio V(x) = q*L/2 - q*x
                taglio_x = (q * L_m / 2) - (q * x)
                # Momento M(x) = (q*x/2) * (L-x)
                momento_x = (q * x / 2) * (L_m - x)
                
                # Deformata u(x) = (q*x / 24*E*I) * (L³ - 2*L*x² + x³) 
                # (Usiamo unità coerenti per la deformata: mm)
                E_pa = e_mean # N/mm2
                I_mm4 = mom_in_trave_c # mm4
                q_nmm = q # kN/m equivale a N/mm
                L_mm = L_m * 1000
                x_mm = x * 1000
                deformata_x = (q_nmm * x_mm / (24 * E_pa * I_mm4)) * ((L_mm**3) - 2 * L_mm * (x_mm**2) + (x_mm**3))/1000

                # CREAZIONE GRAFICI
                fig_diag, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(8, 12))
                plt.subplots_adjust(hspace=0.5)

                # --- Grafico TAGLIO ---
                ax1.plot(x, taglio_x, color='blue', linewidth=2)
                ax1.fill_between(x, taglio_x, color='blue', alpha=0.1)
                ax1.axhline(0, color='black', linewidth=1)
                ax1.set_title("Diagramma del Taglio (V) [kN]")
                ax1.set_ylabel("V [kN]")
                ax1.grid(True, linestyle=':', alpha=0.6)

                # --- Grafico MOMENTO ---
                ax2.plot(x, momento_x, color='red', linewidth=2)
                ax2.fill_between(x, momento_x, color='red', alpha=0.1)
                ax2.axhline(0, color='black', linewidth=1)
                ax2.invert_yaxis()  # In ingegneria il momento si disegna dalla parte delle fibre tese (sotto)
                ax2.set_title("Diagramma del Momento Flettente (M) [kNm]")
                ax2.set_ylabel("M [kNm]")
                ax2.grid(True, linestyle=':', alpha=0.6)

                # --- Grafico DEFORMATA ---
                ax3.plot(x, deformata_x, color='green', linewidth=2)
                ax3.fill_between(x, deformata_x, color='green', alpha=0.1)
                ax3.axhline(0, color='black', linewidth=1)
                ax3.invert_yaxis() # La freccia va verso il basso
                ax3.set_title("Andamento della Deformata (u) [mm]")
                ax3.set_xlabel("Luce trave [m]")
                ax3.set_ylabel("Spostamento [mm]")
                ax3.grid(True, linestyle=':', alpha=0.6)

                st.pyplot(fig_diag)

        if n_piano>1:
            with st.expander(f"INTERPIANO"):
                # Definizione asse x (lunghezza trave in metri)
                xi = np.linspace(0, L_m, 100)
                qi = q_lin_totale_i
                taglio_xi = (qi * L_m / 2) - (qi * xi)
                momento_xi = (qi * xi / 2) * (L_m - xi)
                
                # Deformata u(x) = (q*x / 24*E*I) * (L³ - 2*L*x² + x³) 
                # (Usiamo unità coerenti per la deformata: mm)
                E_pa = e_mean # N/mm2
                I_mm4i = mom_in_trave_i # mm4
                q_nmmi = qi # kN/m equivale a N/mm
                x_mmi = xi * 1000
                deformata_xi = (q_nmmi * x_mmi / (24 * E_pa * I_mm4i)) * (L_mm**3 - 2 * L_mm * x_mmi**2 + x_mmi**3)/1000

                # CREAZIONE GRAFICI
                fig_diagi, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(8, 12))
                plt.subplots_adjust(hspace=0.5)

                # --- Grafico TAGLIO ---
                ax1.plot(x, taglio_x, color='blue', linewidth=2)
                ax1.fill_between(x, taglio_x, color='blue', alpha=0.1)
                ax1.axhline(0, color='black', linewidth=1)
                ax1.set_title("Diagramma del Taglio (V) [kN]")
                ax1.set_ylabel("V [kN]")
                ax1.grid(True, linestyle=':', alpha=0.6)

                # --- Grafico MOMENTO ---
                ax2.plot(xi, momento_xi, color='red', linewidth=2)
                ax2.fill_between(xi, momento_xi, color='red', alpha=0.1)
                ax2.axhline(0, color='black', linewidth=1)
                ax2.invert_yaxis()  # In ingegneria il momento si disegna dalla parte delle fibre tese (sotto)
                ax2.set_title("Diagramma del Momento Flettente (M) [kNm]")
                ax2.set_ylabel("M [kNm]")
                ax2.grid(True, linestyle=':', alpha=0.6)

                # --- Grafico DEFORMATA ---
                ax3.plot(xi, deformata_xi, color='green', linewidth=2)
                ax3.fill_between(xi, deformata_xi, color='green', alpha=0.1)
                ax3.axhline(0, color='black', linewidth=1)
                ax3.invert_yaxis() # La freccia va verso il basso
                ax3.set_title("Andamento della Deformata (u) [mm]")
                ax3.set_xlabel("Luce trave [m]")
                ax3.set_ylabel("Spostamento [mm]")
                ax3.grid(True, linestyle=':', alpha=0.6)

                st.pyplot(fig_diagi)

with st.expander(f"🔽 ***PILASTRO***"):
                desc_vincolo = df_vin.loc["Descrizione",scelta_vin]
                beta_vincolo = df_vin.loc["Coeff.beta",scelta_vin]
                tab_f1, tab_f2= st.tabs(["SOLLECITAZIONI & VERIFICA", "DIAGRAMMI"])
                with tab_f1:
                    col_fa, col_fb = st.columns(2)
                    with col_fa:
                        st.write(f"*Coefficiente di vincolo selezionato* (β): **{beta_vincolo}**")
                        st.write(f"*Descrizione* : **{desc_vincolo}**")
                        col_fc, col_fd = st.columns(2)
                        with col_fc:
                                b_pil = st.number_input(f"*Base del pilastro (cm)*", value=20, min_value = 1, max_value = 100, step=1)
                        with col_fd:
                                h_pil = st.number_input(f"*Larghezza del pilastro (cm)*", value=20, min_value = 1, max_value = 100, step=1)

                        are_p = (b_pil*10)*(h_pil*10) # mm^2
                        q_pilastro = (b_pil/100) * (h_pil/100)*(h_piano/100)*p_medio #kN
                        I_min = min(((b_pil*10) * (h_pil*10)**3)/12, ((h_pil*10) * (b_pil*10)**3)/12) #mm^4
                        rad_imin=I_min / are_p
                        i_min = math.sqrt(rad_imin) # raggio d'inerzia mm
                        l_eff= (h_piano*10)*beta_vincolo #mm
                        
                        lambda_asta = l_eff / i_min # Snellezza
                        A_lambda_rel = (lambda_asta / 3.141)
                        e_mean_1 =e_mean*2/3 #N/mm^2
                        B_lambda_rel =(f_mk/e_mean_1)/1000
                        C_lambda_rel = math.sqrt(B_lambda_rel)
                        lambda_rel =(A_lambda_rel)*(C_lambda_rel)
                        
                        # Coefficiente di instabilità k_c (Eurocodice 5)
                        beta_c = 0.1 if "Lamellare Incollato" in scelta_legno else 0.2 #coeff.imperfezione
                        k = (1 + (beta_c*(lambda_rel - 0.3)) + (lambda_rel**2))/2  # par.ausiliario
                        kcA = (k**2) - (lambda_rel**2)
                        kcB = k + math.sqrt(max(0, kcA))
                        kc = 1 / kcB # Non può essere superiore a 1                        
                        f_cd = res_fmd_c*0.85

                        peso_trave_c = p_trave_c*(l_max_cm/100) # kN
                        peso_travetto_c = p_travetto_c*(l_max_cm/100)
                        p_t_coper =peso_trave_c+ peso_travetto_c
                        if n_piano > 1:
                                peso_trave_i = p_trave_i*(l_max_cm/100)
                        else:
                                peso_trave_i=0.0
                        if n_piano > 1:
                                peso_travetto_i = p_travetto_i*(l_max_cm/100)
                        else:
                                peso_travetto_i=0.0
                        p_t_inter= peso_trave_i+peso_travetto_i
                        ar_influenza_p = ((l_max_cm/100)*(l_min_cm/100)) #m^2
                        Ned_2 = q_lin_totale_c*(l_max_cm/100) #kN
                        if n_piano > 1:
                                Ned_3 = q_lin_totale_i*(l_max_cm/100)
                        else:
                                Ned_3 = 0.0
                                
                        if n_piano >1:
                                N_ed1 =Ned_2 + (Ned_3*(n_piano - 1))
                        if n_piano <=1:
                                N_ed1 = Ned_2
                                
                        if n_piano >1:
                                q_pil =q_pilastro*(n_piano)
                        if n_piano <=1:
                                q_pil =q_pilastro

                        if n_piano >1:
                                q_tt =p_t_coper + p_t_inter
                        if n_piano <=1:
                                q_tt =p_t_coper
                        st.write(f"*Raggio* : **{Ned_2:.2f}**")
                        N_ed = N_ed1+q_pil+q_tt
                        sigma_cd = (N_ed* 1000) / are_p
                        res_instabilita = kc * f_cd
                        sfrutt_pilastro = (sigma_cd / res_instabilita) * 100                        
                        with col_fc:
                                st.write(f"*Raggio d'inerzia* : **{i_min:.2f} mm**")
                                st.write(f"*Snellezza* : **{lambda_asta:.2f}**")
                                st.write(f"*Snellezza relativa* : **{lambda_rel:.2f}**")
                                st.write(f"*Coeff. instabilità* : **{kc:.2f}**")
                        if sfrutt_pilastro <=95:
                                st.success(f"*La verifica dell'instabilità è soddisfatta.*")
                        if 95 < sfrutt_pilastro <=98:
                                st.warning(f"⚠  *Valori vicino al limite.*")
                        if 98 < sfrutt_pilastro <=102:
                                st.error(f"🚨  **ERRORE** :*Valori oltre il limite, ma entro un range del 2%.*")
                        if sfrutt_pilastro > 102:
                                st.error(f"🚨🚨  **ERRORE : Oltre il limite.**")
                        with col_fd:
                                
                                st.write(f"*Peso pilastro* : **{q_pilastro:.2f} kN**")
                                st.write(f"*Carico assiale* : **{N_ed:.2f} kN**")
                                st.write(f"*Percentuale d'uso* : **{sfrutt_pilastro:.2f} %**")
                                percentuale5_p = max(0.0, min(sfrutt_pilastro / 100, 1.0))
                                st.progress(percentuale5_p)

                with tab_f2:
                        with st.expander(f"***STABILITA'***"):
                            st.subheader("Analisi della Stabilità (Eurocodice 5)")
                            
                            # 1. Generazione dati per la curva (Altezze da 0.5 a 10 metri)
                            altezze_m = np.linspace(0.5, 4, 100)
                            # Calcolo lambda e kc per ogni altezza nel range
                            l_eff_vett = (altezze_m * 1000) * beta_vincolo 
                            lambda_vett = l_eff_vett / i_min
                            lambda_rel_vett = (lambda_vett / np.pi) * np.sqrt(f_mk / e_mean_1)
                            
                            k_vett = 0.5 * (1 + beta_c * (lambda_rel_vett - 0.3) + lambda_rel_vett**2)
                            kc_vett = 1 / (k_vett + np.sqrt(np.maximum(0, k_vett**2 - lambda_rel_vett**2)))
                            kc_vett = np.clip(kc_vett, 0, 1) # Il coefficiente non può superare 1

                            # 2. Creazione del Grafico
                            fig, ax = plt.subplots(figsize=(8, 5))
                            
                            # Disegno la curva di base
                            ax.plot(altezze_m, kc_vett, label='Curva di instabilità $k_c$', color='#1f77b4', linewidth=2)
                            
                            # AGGIUNGO IL PUNTO CORRENTE (Il tuo pilastro)
                            h_attuale_m = h_piano / 100
                            ax.scatter(h_attuale_m, kc, color='red', s=100, zorder=5, label=f'Pilastro attuale ($k_c$: {kc:.2f})')
                            
                            # Etichette e stile
                            ax.set_title(f"Variazione di $k_c$ per sezione {b_pil}x{h_pil} cm", fontsize=12)
                            ax.set_xlabel("Altezza del pilastro (m)")
                            ax.set_ylabel("Coefficiente di instabilità $k_c$")
                            ax.axvline(h_attuale_m, color='red', linestyle='--', alpha=0.3) # Linea verticale di riferimento
                            ax.axhline(kc, color='red', linestyle='--', alpha=0.3)     # Linea orizzontale di riferimento
                            
                            ax.legend()
                            ax.grid(True, which='both', linestyle=':', alpha=0.6)
                            
                            # Visualizzazione su Streamlit
                            st.pyplot(fig)

                            # Nota descrittiva
                            st.info(f"""
                            **Interpretazione del punto:**
                            Il tuo pilastro (alto {h_attuale_m}m) ha un coefficiente $k_c$ di **{kc:.2f}**. 
                            Questo significa che la stabilità globale, riduce la capacità portante del legno del **{(1-kc)*100:.1f}%**.
                            """)
                        with st.expander(f"***SEZIONE***"):
                                    st.subheader("Visualizzazione della Capacità della Sezione")
    
                                    # Creazione della figura
                                    fig_sec, ax_sec = plt.subplots(figsize=(5, 5))
                                    
                                    # 1. Disegno la sezione geometrica totale (Bordo Nero)
                                    sezione_totale = patches.Rectangle((0, 0), b_pil, h_pil, linewidth=2, edgecolor='black', facecolor='none', label='Sezione Geometrica')
                                    ax_sec.add_patch(sezione_totale)
                                    
                                    # 2. Disegno l'area "efficace" influenzata da kc (Area Colorata)
                                    # L'area efficace scala con la radice di kc per mantenere la proporzione visiva
                                    lato_eff = b_pil * math.sqrt(kc) 
                                    offset = (b_pil - lato_eff) / 2
                                    
                                    sezione_kc = patches.Rectangle((offset, offset), lato_eff, lato_eff, linewidth=0, facecolor='#2ca02c', alpha=0.6, label=f'Capacità utile (kc={kc:.2f})')
                                    ax_sec.add_patch(sezione_kc)
                                    
                                    # Impostazioni assi
                                    ax_sec.set_xlim(-5, b_pil + 5)
                                    ax_sec.set_ylim(-5, h_pil + 5)
                                    ax_sec.set_aspect('equal')
                                    ax_sec.set_xlabel("cm")
                                    ax_sec.set_ylabel("cm")
                                    ax_sec.set_title(f"Impatto dell'Instabilità sulla Sezione {b_pil}x{h_pil}")
                                    ax_sec.legend(loc='upper center', bbox_to_anchor=(0.5, -0.1))
                                    
                                    st.pyplot(fig_sec)
                                    
                                    st.write(f"""
                                    > **Nota Tecnica:** L'area verde rappresenta la porzione di resistenza del legno che puoi effettivamente sfruttare. 
                                    > Il restante **{((1-kc)*100):.1f}%** dell'area è "sprecato" per contrastare il rischio di sbandamento laterale.
                                    """)

import io
from fpdf import FPDF

with st.expander("🖨️ **RELAZIONE TECNICA**"):
    st.write("Scarica il documento tecnico in PDF.")

    def genera_pdf_globale():
        pdf = FPDF()
        pdf.add_page()
        
        # --- INTESTAZIONE PROFESSIONALE ---
        pdf.set_font("Helvetica", 'B', 16)
        pdf.cell(0, 10, "RELAZIONE TECNICA DI CALCOLO STRUTTURALE", ln=True, align='C')
        pdf.set_font("Helvetica", 'I', 10)
        pdf.cell(0, 5, "Analisi Solaio, Trave e Pilastro in Legno", ln=True, align='C')
        pdf.ln(10)
# --- dati scelti
        pdf.set_font("Helvetica", 'B', 12)
        pdf.set_fill_color(240, 240, 240)
        pdf.cell(0, 10, "1. DATI TECNICI", ln=True, fill=True)
        pdf.set_font("Helvetica", size=10)
        pdf.cell(0, 7, f"Tipo di legno: {scelta_legno}", ln=True)
        pdf.cell(0, 7, f"Classe: {scelta_classe_legno}", ln=True)
        pdf.cell(0, 7, f"Resistenza a flessione: {f_mk:.2f} N/mm²", ln=True)
        pdf.cell(0, 7, f"Resistenza a taglio: {f_vk:.2f} N/mm²", ln=True)
        pdf.cell(0, 7, f"Modulo elastico: {eo_mean_mm:.0f} N/mm²", ln=True)
        pdf.cell(0, 7, f"Carico neve: {carico_zona:.2f} kN/m²", ln=True)
        pdf.cell(0, 7, f"Categoria ambiente: {scelta_amb}", ln=True)
        pdf.cell(0, 7, f"Carico variabile: {q_amb} kN/m²", ln=True)
# GEOMETRIE
        pdf.set_font("Helvetica", 'B', 12)
        pdf.set_fill_color(240, 240, 240)
        pdf.cell(0, 10, "2. GEOMETRIE", ln=True, fill=True)
        pdf.set_font("Helvetica", size=10)
        pdf.cell(0, 7, f"Luce massima: {l_max_cm} cm", ln=True)
        pdf.cell(0, 7, f"Luce minima: {l_min_cm} cm", ln=True)
        pdf.cell(0, 7, f"Altezza piano (pilastro): {h_piano} cm", ln=True)
        pdf.cell(0, 7, f"Numero di piani (fuori suolo): {n_piano}", ln=True)
        pdf.cell(0, 7, f"Interasse travetti: {int_travett} cm", ln=True)
        pdf.cell(0, 7, f"# TRAVE DI COPERTURA", ln=True)
        pdf.cell(0, 7, f"Base: {b_trave} cm", ln=True)
        pdf.cell(0, 7, f"Altezza: {h_trave} cm", ln=True)
        pdf.cell(0, 7, f"# TRAVE INTERPIANO", ln=True)
        pdf.cell(0, 7, f"Base: {b_travei} cm", ln=True)
        pdf.cell(0, 7, f"Altezza: {h_travei} cm", ln=True)
        pdf.cell(0, 7, f"# PILASTRO", ln=True)
        pdf.cell(0, 7, f"Base: {b_pil} cm", ln=True)
        pdf.cell(0, 7, f"Altezza: {h_pil} cm", ln=True)
# SOLAIO
        pdf.set_font("Helvetica", 'B', 12)
        pdf.set_fill_color(240, 240, 240)
        pdf.cell(0, 10, "3. CARICHI", ln=True, fill=True)
        pdf.set_font("Helvetica", size=10)
        pdf.cell(0, 7, f"# SOLAIO DI COPERTURA", ln=True)
        pdf.cell(0, 7, f"Spessore totale pacchetto solaio: {spess_tot_c:.2f} cm", ln=True)
        pdf.cell(0, 7, f"Carichi totali lineari copertura: {q_lin_totale_c:.2f} kN/m", ln=True)
        pdf.cell(0, 7, f"# SOLAIO INTERPIANO", ln=True)
        pdf.cell(0, 7, f"Spessore totale pacchetto solaio: {spess_tot_i} cm", ln=True)
        pdf.cell(0, 7, f"Carichi totali lineari interpiano: {q_lin_totale_i:.2f} kN/m", ln=True)
        pdf.cell(0, 7, f"# PILASTRO", ln=True)
        pdf.cell(0, 7, f"Carico assiale: {N_ed} kN", ln=True)        
# SOLLECITAZIONI
        pdf.set_font("Helvetica", 'B', 12)
        pdf.set_fill_color(240, 240, 240)
        pdf.cell(0, 10, " 4. ANALISI SOLLECITAZIONI", ln=True, fill=True)
        pdf.set_font("Helvetica", size=10)
        pdf.cell(0, 7, f"# TRAVE DI COPERTURA", ln=True)
        pdf.cell(0, 7, f"Momento massimo: {mom_max_c:.2f} kNm", ln=True)
        pdf.cell(0, 7, f"Resistenza a taglio: {tau_agente_c:.2f}  N/mm²", ln=True)
        pdf.cell(0, 7, f"Freccia istantanea: {freccia_ist_c:.2f}  mm", ln=True)
        pdf.cell(0, 7, f"Deformabilità: {def_eff_c:.2f}  mm", ln=True)
        pdf.cell(0, 7, f"# TRAVE INTERPIANO", ln=True)
        pdf.cell(0, 7, f"Momento massimo: {mom_max_i:.2f} kNm", ln=True)
        pdf.cell(0, 7, f"Resistenza a taglio: {tau_agente_i:.2f}  N/mm²", ln=True)
        pdf.cell(0, 7, f"Freccia istantanea: {freccia_ist_i:.2f}  mm", ln=True)
        pdf.cell(0, 7, f"Deformabilità: {def_eff_i:.2f}  mm", ln=True)
        pdf.cell(0, 7, f"# PILASTRO", ln=True)
        pdf.cell(0, 7, f"Coefficiente di vincolo: {beta_vincolo}", ln=True)
        pdf.cell(0, 7, f"Snellezza: {lambda_asta:.2f}", ln=True)
        pdf.cell(0, 7, f"Coeff. instabilità: {kc:.2f}", ln=True)

        # --- GRAFICO TRAVE COPERTURA
        pdf.add_page() # Inizia una nuova pagina per i diagrammi
        pdf.set_font("Helvetica", 'B', 14)
        pdf.cell(0, 10, "DIAGRAMMI DELLE SOLLECITAZIONI - TRAVE COPERTURA", ln=True, align='C')
        pdf.ln(5)

        try:
            # 1. Creazione del buffer per l'immagine combinata
            buf_diag = io.BytesIO()
            # 2. Salvataggio della figura intera (che contiene ax1, ax2, ax3)
            # Usiamo dpi=150 per non rendere il PDF troppo pesante
            fig_diag.savefig(buf_diag, format='png', dpi=200, bbox_inches='tight')
            buf_diag.seek(0)
            # 3. Inserimento nel PDF
            # Impostiamo una larghezza (w) di 180mm per occupare quasi tutto il foglio A4
            pdf.image(buf_diag, x=15, y=pdf.get_y(), w=180)
        except NameError:
            pdf.set_font("Helvetica", 'I', 10)
            pdf.cell(0, 10, "Errore: Oggetto 'fig_diag' non trovato nel codice.", ln=True)
        # Ripristino posizione cursore dopo l'immagine (opzionale)
        pdf.ln(180) # Salta lo spazio occupato dall'immagine per eventuale testo successivo
        

        pdf.add_page() # Inizia una nuova pagina per i diagrammi
        pdf.set_font("Helvetica", 'B', 14)
        pdf.cell(0, 10, "DIAGRAMMI DELLE SOLLECITAZIONI - TRAVE INTERPIANO", ln=True, align='C')
        pdf.ln(5)

        try:
            # 1. Creazione del buffer per l'immagine combinata
            buf_diagi = io.BytesIO()
            # 2. Salvataggio della figura intera (che contiene ax1, ax2, ax3)
            # Usiamo dpi=150 per non rendere il PDF troppo pesante
            fig_diag.savefig(buf_diagi, format='png', dpi=200, bbox_inches='tight')
            buf_diag.seek(0)
            # 3. Inserimento nel PDF
            # Impostiamo una larghezza (w) di 180mm per occupare quasi tutto il foglio A4
            pdf.image(buf_diag, x=15, y=pdf.get_y(), w=180)
        except NameError:
            pdf.set_font("Helvetica", 'I', 10)
            pdf.cell(0, 10, "Errore: Oggetto 'fig_diag' non trovato nel codice.", ln=True)
        # Ripristino posizione cursore dopo l'immagine (opzionale)
        pdf.ln(180) # Salta lo spazio occupato dall'immagine per eventuale testo successivo
        
        return bytes(pdf.output())

    if st.button("📝 Genera Report Strutturale Completo"):
        try:
            report_finale = genera_pdf_globale()
            st.download_button(
                label="📥 Scarica Report Tecnico (PDF)",
                data=report_finale,
                file_name=f"Relazione_Strutturale_Legno.pdf",
                mime="application/pdf"
            )
            st.success("PDF creato con successo!")
        except Exception as e:
            st.error(f"Errore: {e}. Controlla i nomi delle variabili grafiche.")
