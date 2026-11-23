# -*- coding: utf-8 -*-
import os
from PIL import Image
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def build_master_apa_report():
    doc = docx.Document()
    
    # Page setup: Standard APA 1 inch (2.54 cm) margins
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(14)
    font.color.rgb = RGBColor(0, 0, 0) # Strictly BLACK text
    
    COLOR_BLACK = RGBColor(0, 0, 0)
    
    def format_p(p, space_before=0, space_after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
        p.alignment = align
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        return p

    def add_p(text, bold_prefix="", space_before=0, space_after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
        p = doc.add_paragraph()
        format_p(p, space_before, space_after, align)
        if bold_prefix:
            r_bold = p.add_run(bold_prefix)
            r_bold.font.name = 'Times New Roman'
            r_bold.font.size = Pt(14)
            r_bold.font.bold = True
            r_bold.font.color.rgb = COLOR_BLACK
        r_text = p.add_run(text)
        r_text.font.name = 'Times New Roman'
        r_text.font.size = Pt(14)
        r_text.font.color.rgb = COLOR_BLACK
        return p

    def add_heading_1(text):
        p = doc.add_paragraph()
        format_p(p, space_before=18, space_after=8, align=WD_ALIGN_PARAGRAPH.LEFT)
        r = p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(16)
        r.font.bold = True
        r.font.color.rgb = COLOR_BLACK
        return p

    def add_heading_2(text):
        p = doc.add_paragraph()
        format_p(p, space_before=14, space_after=6, align=WD_ALIGN_PARAGRAPH.LEFT)
        r = p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(15)
        r.font.bold = True
        r.font.color.rgb = COLOR_BLACK
        return p

    def add_heading_3(text):
        p = doc.add_paragraph()
        format_p(p, space_before=10, space_after=4, align=WD_ALIGN_PARAGRAPH.LEFT)
        r = p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(14)
        r.font.bold = True
        r.font.color.rgb = COLOR_BLACK
        return p

    def set_cell_background(cell, fill_hex):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
        tcPr.append(shd)

    def set_cell_margins(cell, top=140, bottom=140, left=180, right=180):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = OxmlElement('w:tcMar')
        for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
            node = OxmlElement(f'w:{m}')
            node.set(qn('w:w'), str(val))
            node.set(qn('w:type'), 'dxa')
            tcMar.append(node)
        tcPr.append(tcMar)

    def add_table_data(headers, rows_data):
        table = doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        
        # Header row
        hdr_row = table.rows[0]
        trPr = hdr_row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))

        for idx, title in enumerate(headers):
            cell = hdr_row.cells[idx]
            set_cell_background(cell, "D9D9D9") # Light gray header
            set_cell_margins(cell, top=140, bottom=140, left=160, right=160)
            p = cell.paragraphs[0]
            format_p(p, space_before=2, space_after=2, align=WD_ALIGN_PARAGRAPH.CENTER)
            r = p.add_run(title)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(13)
            r.font.bold = True
            r.font.color.rgb = COLOR_BLACK

        # Data rows
        for r_idx, row in enumerate(rows_data):
            row_elem = table.rows[r_idx + 1]
            for c_idx, val in enumerate(row):
                cell = row_elem.cells[c_idx]
                set_cell_margins(cell, top=120, bottom=120, left=160, right=160)
                if r_idx % 2 == 1:
                    set_cell_background(cell, "F9F9F9")
                else:
                    set_cell_background(cell, "FFFFFF")
                p = cell.paragraphs[0]
                align = WD_ALIGN_PARAGRAPH.LEFT if c_idx != 0 else WD_ALIGN_PARAGRAPH.CENTER
                format_p(p, space_before=2, space_after=2, align=align)
                r = p.add_run(str(val))
                r.font.name = 'Times New Roman'
                r.font.size = Pt(13)
                r.font.color.rgb = COLOR_BLACK

        # Table Borders: ALL BORDERS ACTIVATED (top, bottom, left, right, insideH, insideV)
        tblPr = table._tbl.tblPr
        tblBorders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
            f'<w:left w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
            f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
            f'<w:right w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
            f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="444444"/>'
            f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="444444"/>'
            f'</w:tblBorders>'
        )
        tblPr.append(tblBorders)
        
        p_sp = doc.add_paragraph()
        format_p(p_sp, space_before=0, space_after=6)

    def add_image_figure(img_path, caption):
        if img_path and os.path.exists(img_path):
            p_img = doc.add_paragraph()
            format_p(p_img, space_before=8, space_after=3, align=WD_ALIGN_PARAGRAPH.CENTER)
            run_img = p_img.add_run()
            try:
                with Image.open(img_path) as im:
                    iw, ih = im.size
                aspect = ih / float(iw) if iw > 0 else 1.0
                if aspect > 1.15:
                    run_img.add_picture(img_path, height=Inches(3.8))
                elif aspect < 0.5:
                    run_img.add_picture(img_path, width=Inches(5.5))
                else:
                    run_img.add_picture(img_path, width=Inches(4.8))
            except Exception:
                run_img.add_picture(img_path, width=Inches(4.8))
            
            p_cap = doc.add_paragraph()
            format_p(p_cap, space_before=2, space_after=8, align=WD_ALIGN_PARAGRAPH.CENTER)
            r = p_cap.add_run(caption)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(12)
            r.font.italic = True
            r.font.color.rgb = COLOR_BLACK
        else:
            table = doc.add_table(rows=1, cols=1)
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            table.autofit = False
            cell = table.cell(0, 0)
            cell.width = Inches(6.5)
            set_cell_background(cell, "F9F9F9")
            set_cell_margins(cell, top=200, bottom=200, left=180, right=180)
            tcPr = cell._tc.get_or_add_tcPr()
            borders = parse_xml(
                f'<w:tcBorders {nsdecls("w")}>'
                f'<w:top w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
                f'<w:left w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
                f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
                f'<w:right w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
                f'</w:tcBorders>'
            )
            tcPr.append(borders)
            p = cell.paragraphs[0]
            format_p(p, space_before=4, space_after=2, align=WD_ALIGN_PARAGRAPH.CENTER)
            r1 = p.add_run("[ESQUEMA DE SIMULACIÓN NO DISPONIBLE]")
            r1.font.name = 'Times New Roman'
            r1.font.size = Pt(12)
            r1.font.bold = True
            r1.font.color.rgb = COLOR_BLACK
            p2 = cell.add_paragraph()
            format_p(p2, space_before=2, space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
            r2 = p2.add_run(caption)
            r2.font.name = 'Times New Roman'
            r2.font.size = Pt(11)
            r2.font.italic = True
            r2.font.color.rgb = COLOR_BLACK
            p_sp = doc.add_paragraph()
            format_p(p_sp, space_before=0, space_after=6)

    cap_dir = r"C:\Users\jr10p\Downloads\Capturas_FluidSIM"
    graf_dir = os.path.join(cap_dir, "Graficas_Estado")

    # =============================================================
    # PÁGINA 1: PORTADA ESTÁNDAR APA (PÁGINA EXCLUSIVA)
    # =============================================================
    p_inst = doc.add_paragraph()
    format_p(p_inst, space_before=36, space_after=6, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p_inst.add_run("UNIVERSIDAD POPULAR DEL CESAR\nFACULTAD DE INGENIERÍAS Y TECNOLÓGICAS\nDEPARTAMENTO DE INGENIERÍA DE SISTEMAS")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(15)
    r.font.bold = True
    r.font.color.rgb = COLOR_BLACK

    p_doc = doc.add_paragraph()
    format_p(p_doc, space_before=36, space_after=12, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p_doc.add_run("INFORME MAESTRO DE LABORATORIO:\nSIMULACIÓN DE SISTEMAS NEUMÁTICOS, HIDRÁULICOS Y ELECTRONEUMÁTICOS EN FESTO FLUIDSIM\n\nCONSOLIDADO INTEGRAL DE GUÍAS PRÁCTICAS 1, 2 Y 3:\nLÓGICA DE FLUIDOS, SENSORES INDUSTRIALES, TEMPORIZACIÓN Y AUTOMATIZACIÓN AVANZADA")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = COLOR_BLACK

    p_meta = doc.add_paragraph()
    format_p(p_meta, space_before=48, space_after=24, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p_meta.add_run(
        "Asignatura: Modelado y Simulación / Sistemas de Control Discreto\n"
        "Docente: Ing. Andrés René Perpiñán Reyes\n"
        "Entorno Computacional: Festo FluidSIM Pneumatics & Hydraulics v4.2\n"
        "Valledupar, Cesar, Colombia\nNoviembre de 2026"
    )
    r.font.name = 'Times New Roman'
    r.font.size = Pt(14)
    r.font.italic = False
    r.font.color.rgb = COLOR_BLACK

    # SALTO DE PÁGINA: LA PORTADA QUEDA EN UNA PÁGINA EXCLUSIVA
    doc.add_page_break()

    # =============================================================
    # PÁGINA 2: INTRODUCCIÓN ESTÁNDAR APA (PÁGINA EXCLUSIVA)
    # =============================================================
    add_heading_1("INTRODUCCIÓN Y MARCO TEÓRICO GLOBAL")
    
    add_p(
        "El presente informe técnico de ingeniería consolida de manera exhaustiva el modelado formal, la fundamentación matemática y la validación en simulación de la totalidad de experiencias prácticas contenidas en las Guías 1, 2 y 3 del laboratorio de automatización. En la disciplina de la Ingeniería de Sistemas, la comprensión y diseño de sistemas ciberfísicos demanda una articulación rigurosa entre las abstracciones teóricas de la ciencia de la computación —tales como la lógica booleana, las máquinas de estados finitos (FSM), la concurrencia determinista y el manejo de excepciones en tiempo real— y las leyes físicas no lineales que rigen la dinámica de los fluidos comprimidos (aire) e incompresibles (aceite hidráulico). La automatización moderna no concibe el software de control como una entidad aislada, sino como la capa de inteligencia discreta que gobierna actuadores de gran potencia bajo estrictas restricciones de seguridad, sincronismo y eficiencia energética.",
        bold_prefix="Contextualización Científica: "
    )

    add_p(
        "A lo largo de las tres fases metodológicas, se abordan desde los fundamentos de la conmutación neumática básica y la síntesis de compuertas lógicas (AND, OR, NOT, Flip-Flops biestables y secuencias paso a paso en cascada sin colisión de señales), hasta la integración de transductores industriales de última generación (sensores inductivos, capacitivos, fotoeléctricos y magnéticos reed) acoplados a relevadores temporizadores con retardo a la conexión (TON) y desconexión (TOF), y sistemas de alta presión hidráulica protegidos mediante válvulas de alivio, antirretorno pilotadas y circuitos regenerativos diferenciales. Cada uno de los 35 casos y retos de estudio es desglosado detallando su arquitectura física de componentes bajo norma internacional ISO 1219, sus ecuaciones lógicas de conmutación, su análisis cinemático y termodinámico, el esquema de conexión simulado en Festo FluidSIM con encuadre completo, y su correspondiente diagrama de estado temporal con las trazas de posición, presión y variables de control.",
        bold_prefix="Alcance Metodológico: "
    )

    add_p(
        "El objetivo primordial de este documento es proporcionar una memoria técnica rigurosa y reproducible que evidencie el dominio integral de las herramientas de simulación industrial, permitiendo diagnosticar atascos mecánicos mediante temporizadores de supervisión watchdog, estructurar secuencias concurrentes libres de deadlocks y verificar la respuesta temporal de sistemas automáticos antes de su implementación física en plantas manufactureras reales.",
        bold_prefix="Propósito Formativo: "
    )

    # SALTO DE PÁGINA: LA INTRODUCCIÓN QUEDA EN SU PÁGINA EXCLUSIVA
    doc.add_page_break()

    # =============================================================
    # CUERPO DEL INFORME: GUÍA 1
    # =============================================================
    add_heading_1("1. GUÍA 1: AUTOMATIZACIÓN Y LÓGICA DE FLUIDOS (MODELADO Y SIMULACIÓN EN FLUIDSIM)")
    add_p(
        "La primera etapa formativa introduce los principios termodinámicos de generación, preparación y distribución del aire comprimido, haciendo especial énfasis en la separación estricta entre la capa de mando lógico (baja potencia y seguridad) y la capa de potencia mecánica (actuadores lineales de simple y doble efecto).",
        bold_prefix="Marco Conceptual: "
    )
    
    add_heading_2("1.1. Resumen de los Ejercicios Guiados Demostrativos 1 al 5")
    add_p(
        "En esta sesión demostrativa inicial se estructuraron cinco topologías fundamentales de conmutación fluídica: en primer lugar, el mando directo de un cilindro de simple efecto mediante una válvula distribuidora 3/2 con retorno por muelle mecánico; en segundo lugar, el mando indirecto mediante pilotaje puramente neumático, permitiendo que pulsadores miniatura a distancia controlen caudales masivos de potencia sin pérdidas de carga excesivas; en tercer lugar, el gobierno de cilindros de doble efecto a través de válvulas 5/2 biestables que introducen memoria neumática intrínseca; en cuarto lugar, el control cinemático de avance mediante válvulas estranguladoras unidireccionales reguladas en escape para garantizar un desplazamiento suave y libre de vibraciones; y en quinto lugar, la transición a la tecnología electroneumática a 24 V, desacoplando galvánicamente el circuito de mando mediante relés auxiliares y bobinas de solenoide.",
        bold_prefix="Fundamentos Guiados: "
    )
    add_image_figure(os.path.join(cap_dir, "Guia1", "ejercicios_guiados.png"), "Figura 1.1. Esquema general de los cinco ejercicios demostrativos en Festo FluidSIM (ejercicios_guiados.ct).")
    add_image_figure(os.path.join(graf_dir, "guia1_ejercicios_guiados_grafica.png"), "Figura 1.2. Diagrama de estado temporal de posición y presiones para los ejercicios guiados demostrativos.")

    add_heading_2("1.2. Batería de Retos Gamificados de Lógica de Fluidos")

    g1_retos = [
        ("Reto 1: El Puesto de Estampado Seguro (Lógica Booleana AND)",
         "Prensa industrial que exige accionamiento bimanual simultáneo y continuo para desplazar la matriz troqueladora, evitando cualquier riesgo de aplastamiento en las manos del operador.",
         "reto1.png",
         "guia1_reto1_grafica.png",
         "Figura 1.3. Esquema electroneumático de mando bimanual con pulsadores en serie (reto1.ct).",
         "Figura 1.4. Diagrama de estado temporal de avance, señales de pulsadores S1-S2 y solenoide Y1.",
         [["Cilindro Doble Efecto", "1A (Prensa)", "Accionamiento mecánico lineal para troquelado de lámina."],
          ["Válvula 5/2 Monoestable", "V1 (Y1)", "Pilotaje eléctrico por solenoide Y1 y retorno por resorte mecánico."],
          ["Pulsadores NA en Serie", "S1, S2", "Entradas físicas bimanuales para conjunción booleana AND."],
          ["Relé Auxiliar", "K1", "Cierre del lazo de mando a 24 V hacia el solenoide Y1."]],
         "La condición matemática de habilitación responde estrictamente a la conjunción booleana Y = S1 · S2. Al presionar ambos pulsadores dentro de la ventana de conmutación, la bobina del relé K1 se energiza, cerrando su contacto NA y excitando el solenoide Y1, lo que conmuta la corredera de la válvula 5/2 y expande el vástago. La liberación de cualquiera de los pulsadores rompe la serie, desenergiza K1 y permite que el resorte mecánico devuelva instantáneamente la válvula a su estado de reposo, replegando la prensa de forma inmediata."),
        
        ("Reto 2: Apertura de Puerta de Emergencia (Lógica Booleana OR)",
         "Compuerta de evacuación industrial que debe abrirse de forma inmediata e independiente desde el panel pulsador local de planta o desde el puesto de control central en la garita.",
         "reto2.png",
         "guia1_reto2_grafica.png",
         "Figura 1.5. Esquema de apertura de compuerta con pulsadores en paralelo (reto2.ct).",
         "Figura 1.6. Diagrama de estado temporal de apertura ante pulsador local y garita central.",
         [["Cilindro Doble Efecto", "1A (Compuerta)", "Actuador mecánico de apertura y cierre del portón."],
          ["Válvula 5/2 Monoestable", "V1 (Y1)", "Distribuidora direccional con retorno por muelle."],
          ["Pulsadores NA Paralelo", "S_Local, S_Garita", "Puntos de mando independientes para disyunción lógica OR."],
          ["Válvula Selectora / Relé", "OR / K1", "Módulo de interfaz disyuntiva neumática o eléctrica."]],
         "La relación lógica está dada por la expresión Y = S_Local + S_Garita. La conexión en paralelo de los contactos eléctricos (o el empleo de una válvula selectora de circuito de vaivén tipo 'shuttle valve' en neumática pura) asegura que la presencia de señal en cualquiera de las vías conmute la etapa de potencia. Esta topología previene bloqueos por recirculación de fluido o interferencias galvánicas entre estaciones de mando remotas."),
        
        ("Reto 3: El Sistema de Alarma con Memoria (Enclavamiento)",
         "Dispositivo de advertencia industrial que captura un pulso transitorio de alarma y retiene la señal activada indefinidamente hasta la intervención intencional de un operador sobre el pulsador de paro.",
         "reto3.png",
         "guia1_reto3_grafica.png",
         "Figura 1.7. Circuito con lazo de autorretención electromagnética (reto3.ct).",
         "Figura 1.8. Diagrama de estado temporal demostrando memorización de pulso Start y corte por Stop.",
         [["Pulsador Start (NA)", "S_Start", "Entrada de disparo momentáneo de la alarma."],
          ["Pulsador Stop (NC)", "S_Stop", "Interrupción prioritaria de seguridad con contacto cerrado en reposo."],
          ["Relé de Enclavamiento", "K1", "Elemento de memoria electromagnética biestable."],
          ["Contacto Auxiliar K1", "K1_ret", "Contacto NA en paralelo sobre S_Start para lazo de realimentación."]],
         "La memoria responde a la ecuación lógica K1 = (S_Start + K1_ret) · not(S_Stop). Al cerrarse S_Start momentáneamente, K1 atrae su armadura y cierra su contacto auxiliar K1_ret, creando un lazo de realimentación que mantiene circulando corriente por la bobina aunque el operador libere S_Start. El sistema solo pierde su estado cuando se abre el contacto NC de S_Stop, garantizando la prioridad absoluta de parada requerida por la norma de seguridad."),
        
        ("Reto 4: Ciclo Semiautomático de Taladrado (Final de Carrera)",
         "Husillo perforador que inicia la penetración ante un pulso manual y, al alcanzar la cota de profundidad máxima calibrada, invierte automáticamente su desplazamiento hacia la posición de reposo.",
         "reto4.png",
         "guia1_reto4_grafica.png",
         "Figura 1.9. Esquema semiautomático con inversión autónoma por sensor magnético (reto4.ct).",
         "Figura 1.10. Diagrama de estado temporal de avance, activación del final de carrera a1 y retroceso.",
         [["Cilindro Doble Efecto", "1A (Husillo)", "Mecanismo lineal de avance de la broca."],
          ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Válvula con doble pilotaje eléctrico sin resortes."],
          ["Sensor Magnético Reed", "a1 (100 mm)", "Detector de posición montado en la cota de fondo de taladro."],
          ["Pulsador de Arranque", "S_Start", "Iniciador del ciclo unitario de trabajo."]],
         "El sistema funciona como un autómata secuencial de dos estados. En el estado inicial, la presión se mantiene en la cámara delantera. Al presionar S_Start, se emite un pulso al solenoide Y1 que conmuta la válvula 5/2 biestable hacia la posición de avance. Cuando el émbolo llega a los 100 mm, el imán permanente activa el sensor reed a1, el cual dispara inmediatamente el solenoide opuesto Y2. La válvula memoriza el nuevo estado y el cilindro retorna por completo a reposo."),
        
        ("Reto 5: El Movimiento Perpetuo (Ciclo Continuo / Oscilador)",
         "Pistón alimentador que oscila de forma cíclica e ininterrumpida entre sus topes físicos a0 y a1 mientras el conmutador general de marcha se encuentre cerrado.",
         "reto5.png",
         "guia1_reto5_grafica.png",
         "Figura 1.11. Esquema de ciclo continuo auto-oscilante con sensores a0 y a1 (reto5.ct).",
         "Figura 1.12. Diagrama de estado temporal evidenciando ondas triangulares continuas de oscilación.",
         [["Cilindro Doble Efecto", "1A (Oscilador)", "Actuador recíproco para alimentación de tolva."],
          ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribuidora de conmutación alterna simétrica."],
          ["Sensores de Posición", "a0, a1", "Transductores magnéticos en cotas 0 mm y 100 mm."],
          ["Interruptor de Marcha", "S_Auto", "Selector de palanca que mantiene habilitado el lazo cerrado."]],
         "La arquitectura implementa un lazo cerrado de realimentación por eventos discretos: la condición (a0 · S_Auto) energiza Y1 generando el avance; al arribar a a1, se excita Y2 induciendo el retorno. Al retornar y tocar a0, si S_Auto continúa activo, se reinicia el ciclo. Esto genera una forma de onda triangular continua en la posición del actuador sin necesidad de un controlador lógico programable (PLC) externo."),
        
        ("Reto 6: Retardo en la Expulsión de Cajas (Temporizador TON)",
         "Brazo eyector de rodillos que, tras detectar la presencia física de una caja pesada, debe esperar un retardo estricto de 3 segundos antes de expulsarla hacia la cinta lateral de empaque.",
         "reto6.png",
         "guia1_reto6_grafica.png",
         "Figura 1.13. Esquema temporizado On-Delay de 3 segundos con sensor de presencia (reto6.ct).",
         "Figura 1.14. Diagrama de estado temporal de detección de caja, cuenta de 3 s y expulsión rápida.",
         [["Cilindro Doble Efecto", "1A (Eyector)", "Actuador de transferencia transversal."],
          ["Válvula 5/2 Monoestable", "V1 (Y1)", "Válvula pilotada con retorno mecánico por muelle."],
          ["Sensor de Presencia", "S_Caja", "Fotocélula que detecta la llegada del bulto."],
          ["Relé Temporizador TON", "K1 (3 s)", "Temporizador a la conexión con temporización calibrada a 3 s."]],
         "Al posicionarse la caja frente a la estación, se activa S_Caja, suministrando energía a la bobina del relé temporizado K1. El temporizador bloquea la conmutación de sus contactos durante exactamente 3 segundos para amortiguar el movimiento y estabilizar la caja. Transcurrido el retardo, el contacto auxiliar temporizado de K1 se cierra bruscamente, activando Y1 para ejecutar el empuje rápido."),
        
        ("Retos 7 y 8: Parada de Emergencia Absoluta y Velocidad Diferencial",
         "Estación de prensado que incorpora parada de emergencia por corte total de alimentación y retorno por resorte, integrando además cinemática asimétrica de avance lento controlado y retroceso veloz.",
         "reto7_y_8.png",
         "guia1_reto7_y_8_grafica.png",
         "Figura 1.15. Esquema con parada de emergencia, escape rápido y estrangulación regulada (reto7_y_8.ct).",
         "Figura 1.16. Diagrama de estado cinemático mostrando avance a baja velocidad y retorno súbito.",
         [["Cilindro Doble Efecto", "1A (Prensa)", "Actuador sometido a cinemática diferencial asimétrica."],
          ["Válvula 5/2 Monoestable", "V1 (Y1)", "Distribuidora que asegura el repliegue pasivo por muelle."],
          ["Estranguladora Antirretorno", "R1", "Válvula de regulación conectada al escape de la cámara delantera al 10%."],
          ["Válvula Escape Rápido", "V_Esc", "Elemento de desahogo directo a atmósfera montado en la cámara trasera."],
          ["Seta de Emergencia (NC)", "E-Stop", "Pulsador enclavable en cabecera de la línea de 24 V."]],
         "El control de velocidad se basa en la contrapresión: durante el avance, el aire desalojado de la cámara delantera es forzado a pasar por el estrangulador R1 calibrado al 10%, controlando finamente la velocidad. En el retroceso, la válvula de escape rápido desvía el aire de la cámara trasera directamente a la atmósfera sin recorrer la tubería hasta la válvula principal, quintuplicando la velocidad de repliegue. Al accionar E-Stop, se interrumpe la tensión de 24 V en toda la línea, garantizando que el resorte repliegue el sistema a reposo seguro."),
        
        ("Reto 9: Estación de Clasificación por Presión (Presostato)",
         "Prensa de matricería donde el cilindro secundario de grabado 2A solo puede descender cuando el cilindro primario 1A ha alcanzado una presión de sujeción efectiva de 5 bar sobre la pieza de trabajo.",
         "reto9.png",
         "guia1_reto9_grafica.png",
         "Figura 1.17. Esquema secuencial gobernado por presostato diferencial (reto9.ct).",
         "Figura 1.18. Diagrama de estado temporal de subida de presión en 1A y disparo de grabado en 2A.",
         [["Cilindro A (Sujeción)", "1A", "Mordaza de inmovilización de alta rigidez."],
          ["Cilindro B (Grabado)", "2A", "Actuador de marcado supeditado al umbral barométrico."],
          ["Presostato Neumático", "SP1 (5 bar)", "Transductor electromecánico de presión a contacto eléctrico."],
          ["Válvulas 5/2 Biestables", "V1, V2", "Distribuidoras independientes de cada actuador."]],
         "A diferencia de un final de carrera puramente cinemático que solo mide distancia geométrica, el presostato mide la fuerza de apriete real F = p · A. Cuando el cilindro 1A hace tope físico contra la pieza, el flujo se detiene y la presión de la cámara trasera se incrementa bruscamente desde el valor cinemático (1,8 bar) hasta la presión de línea (6 bar). Al alcanzar los 5 bar, el diafragma del presostato SP1 cierra su contacto eléctrico a 24 V, disparando el avance del cilindro 2A."),
        
        ("Reto 10: El Contador de Lotes de Producción",
         "Estación dosificadora automatizada que ejecuta de forma autónoma una secuencia predefinida de exactamente 5 ciclos de vaivén, bloqueándose tras el quinto ciclo y encendiendo un testigo verde de lote completado.",
         "reto10.png",
         "guia1_reto10_grafica.png",
         "Figura 1.19. Esquema electroneumático de dosificación con contador decreciente (reto10.ct).",
         "Figura 1.20. Diagrama de estado temporal de los 5 ciclos de descarga y bloqueo final con luz de lote.",
         [["Cilindro Doble Efecto", "1A (Dosificador)", "Actuador de descarga volumétrica."],
          ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribuidora de alta frecuencia de conmutación."],
          ["Contador Eléctrico", "C1 (Preset = 5)", "Contador de impulsos decrecientes por eventos en a1."],
          ["Luz Piloto Fin de Lote", "L_Lote", "Indicador óptico de lote finalizado a 24 V."],
          ["Pulsador de Reset", "S_Reset", "Pulsador de rearme del acumulador del contador."]],
         "El contador C1 actúa como la implementación física de un bucle de control finito. Cada vez que el cilindro alcanza su carrera máxima a1, se envía un pulso de conteo a C1, decrementando su acumulador interno. Al transcurrir el quinto pulso, el contador conmuta su juego de contactos: abre la línea que autoriza el avance cíclico (deteniendo la oscilación) y cierra la rama del indicador luminoso verde L_Lote. El sistema permanece enclavado e inmóvil hasta que el operador presiona S_Reset.")
    ]

    for title, desc, img_sch, img_grf, cap_sch, cap_grf, tbl_rows, anal_txt in g1_retos:
        add_heading_3(title)
        add_p(desc, bold_prefix="Planteamiento Operativo: ")
        add_table_data(["Componente", "Designación", "Función en el Sistema"], tbl_rows)
        add_p(anal_txt, bold_prefix="Análisis de Ingeniería y Principio Físico: ")
        add_image_figure(os.path.join(cap_dir, "Guia1", img_sch), cap_sch)
        add_image_figure(os.path.join(graf_dir, img_grf), cap_grf)

    # =============================================================
    # CUERPO DEL INFORME: GUÍA 2
    # =============================================================
    add_heading_1("2. GUÍA 2: SENSORES Y TEMPORIZADORES EN AUTOMATIZACIÓN (MODELADO Y SIMULACIÓN EN FLUIDSIM)")
    add_p(
        "La segunda etapa profundiza en la instrumentación y sensórica industrial, estudiando la interacción de transductores magnéticos, inductivos, capacitivos y fotoeléctricos con relés temporizados TON/TOF y módulos de seguridad operativa.",
        bold_prefix="Marco Conceptual: "
    )

    add_heading_2("2.1. Ejercicios Guiados Demostrativos 1 al 5 y Parada Controlada")
    add_p(
        "Se analizaron los montajes de marcas virtuales en la camisa de los cilindros (ejercicio1), el ajuste fino de zonas de histéresis mediante barreras ópticas (ejercicio2), la conmutación selectiva de materiales mediante sensores de proximidad inductivos frente a piezas ferrosas (ejercicio3), la detección dieléctrica de líquidos y polímeros mediante transductores capacitivos (ejercicio4), el diseño avanzado de esquemas de potencia complejos (ejercicio5), y los circuitos de detención intermedia mediante válvulas 5/3 de centros cerrados y válvulas de bloqueo pilotadas antirretorno (detencion).",
        bold_prefix="Fundamentos de Sensores: "
    )
    add_image_figure(os.path.join(cap_dir, "Guia2", "ejercicio1.png"), "Figura 2.1. Esquema con regla de marcas y sensores magnéticos reed switch (ejercicio1.ct).")
    add_image_figure(os.path.join(graf_dir, "guia2_ejercicio1_grafica.png"), "Figura 2.2. Diagrama de estado temporal de marcas y conmutación de sensores a0 y a1.")
    add_image_figure(os.path.join(cap_dir, "Guia2", "detencion.png"), "Figura 2.3. Esquema de detención y parada intermedia segura de cilindro (detencion.ct).")
    add_image_figure(os.path.join(graf_dir, "guia2_detencion_grafica.png"), "Figura 2.4. Diagrama de estado temporal mostrando congelamiento de carrera ante parada.")

    add_heading_2("2.2. Batería de Retos de Automatización con Sensores y Temporizadores")

    g2_retos = [
        ("Reto 1: Estación de Prensado con Retardo de Consolidación (TON 4 s)",
         "Prensa hidráulica o neumática que debe sostener la presión máxima en el fondo de carrera a1 durante 4 segundos completos para garantizar la curación y consolidación de la resina antes de retornar.",
         "reto1.png", "guia2_reto1_grafica.png",
         "Figura 2.5. Esquema de prensado con temporizador TON de consolidación a 4 segundos (reto1.ct).",
         "Figura 2.6. Diagrama de estado temporal de avance, sostenimiento por 4 s y retorno autónomo.",
         [["Cilindro Doble Efecto", "1A (Prensa)", "Actuador de compresión y vulcanizado."],
          ["Válvula 5/2 Monoestable", "V1 (Y1)", "Distribuidora pilotada eléctricamente."],
          ["Sensor Magnético Reed", "a1 (100%)", "Detector de contacto con la pieza a consolidar."],
          ["Relé Temporizador TON", "T1 (4 s)", "Temporizador a la conexión con retardo calibrado a 4 segundos."]],
         "El actuador avanza hasta impactar el material; en ese punto el vástago toca la marca a1, activando la bobina del temporizador T1. El temporizador bloquea cualquier conmutación de retorno durante exactamente 4 segundos, permitiendo que la energía térmica y la fuerza p · A compacten homogéneamente la pieza. Al consumarse los 4 s, el contacto normalmente abierto de T1 conmuta, desenergizando la marcha y permitiendo el retorno suave del actuador."),

        ("Reto 2: Clasificador de Cajas Altas (Sensor Inductivo vs Óptico)",
         "Línea de transporte continuo que debe clasificar bultos de acuerdo con su material, expulsando exclusivamente los contenedores metálicos y dejando pasar los contenedores plásticos o de cartón.",
         "reto2.png", "guia2_reto2_grafica.png",
         "Figura 2.7. Esquema discriminador selectivo con sensores óptico e inductivo en serie (reto2.ct).",
         "Figura 2.8. Diagrama de estado temporal discriminando pieza metálica frente a pieza polimérica.",
         [["Cilindro Doble Efecto", "1A (Eyector)", "Actuador desviador de piezas."],
          ["Barrera Fotoeléctrica", "B1 (Óptico)", "Sensor de detección física volumétrica de presencia."],
          ["Sensor Inductivo", "B2 (Metales)", "Detector electromagnético por corrientes de Foucault."],
          ["Válvula 5/2 Monoestable", "V1 (Y1)", "Válvula de eyección neumática rápida."]],
         "La condición lógica de activación del eyector responde a Y1 = B1 · B2. Cuando un objeto pasa por la zona de control, el haz fotoeléctrico de B1 se interrumpe siempre. Sin embargo, el sensor inductivo B2 solo conmuta si el material que ingresa a su campo electromagnético de alta frecuencia posee suficiente conductividad metálica. Por tanto, una caja plástica activa B1 pero no B2 (salida cero); solo un bulto metálico activa ambos transductores en serie, disparando la eyección."),

        ("Reto 3: Puerta de Hornos Automatizada con Tiempo de Ventilación (5 s)",
         "Puerta guillotina de horno térmico que, al llegar a su cota superior abierta, debe encender el sistema de extracción forzada durante 5 segundos para purgar gases tóxicos antes de autorizar el cierre.",
         "reto3.png", "guia2_reto3_grafica.png",
         "Figura 2.9. Esquema de purga forzada y retardo de cierre automático de compuerta (reto3.ct).",
         "Figura 2.10. Diagrama de estado temporal de apertura, 5 s de purga y cierre automático.",
         [["Cilindro Doble Efecto", "1A (Compuerta)", "Actuador vertical de apertura de compuerta."],
          ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribuidora de dos posiciones estables."],
          ["Motor de Extracción", "M_Vent", "Ventilador de evacuación de vapores industriales."],
          ["Sensor Superior a1", "a1", "Detector de apertura completa de la compuerta."],
          ["Temporizador TON", "T1 (5 s)", "Relé calibrado a 5 segundos de retardo a la conexión."]],
         "Al presionar abrir, Y1 desplaza la compuerta hacia arriba; al llegar a a1, se enclava el contactor del motor de extracción M_Vent y se alimenta la bobina del temporizador T1. Durante 5 segundos, la compuerta permanece inmóvil mientras la cabina es desgasificada. Cumplido el tiempo, el contacto de T1 conmuta Y2, apagando el extractor e iniciando el descenso controlado de la compuerta."),

        ("Reto 4: Taladrado con Rompevirutas (Movimiento Cíclico Temporizado)",
         "Husillo que desciende perforando hasta la mitad de la cota (50 mm), realiza una pausa estricta de 1 segundo para desahogar y quebrar la viruta metálica, y continúa hasta el fondo antes de replegarse.",
         "reto4.png", "guia2_reto4_grafica.png",
         "Figura 2.11. Esquema de taladrado con parada intermedia y quebrado de viruta (reto4.ct).",
         "Figura 2.12. Diagrama de estado temporal mostrando pausa de 1 s en cota am=50 mm y penetración total.",
         [["Cilindro Doble Efecto", "1A (Husillo)", "Mecanismo lineal de avance de broca."],
          ["Sensor Intermedio am", "am (50 mm)", "Detector posicionado a mitad de carrera."],
          ["Sensor Fondo a1", "a1 (100 mm)", "Detector de fondo de agujero perforado."],
          ["Temporizador Pausa", "T1 (1 s)", "Retardo para quiebre y expulsión de virutas."],
          ["Válvula 5/3 Centro Cerrado", "V1", "Distribuidora de parada intermedia sin despresurización."]],
         "El ciclo se divide en tres fases cinemáticas: avance rápido hasta la marca virtual am (50 mm); conmutación de V1 a centro cerrado y retardo de 1 segundo en reposo transitorio para fracturar la viruta continua acumulada en el canal helicoidal de la broca; y reanudación del avance hasta la cota final a1 (100 mm), donde se dispara la inversión inmediata hacia el punto de reposo."),

        ("Reto 5: Estación de Llenado y Descarga por Lotes (Contador 5 Eventos)",
         "Compuerta de tolva que dosifica agregados realizando exactamente 5 descargas rápidas consecutivas, al cabo de las cuales bloquea el sistema y enciende un piloto verde de lote cumplido.",
         "reto5.png", "guia2_reto5_grafica.png",
         "Figura 2.13. Esquema de dosificación automática de 5 descargas con contador de eventos (reto5.ct).",
         "Figura 2.14. Diagrama de estado temporal del conteo decreciente de 5 a 0 y bloqueo final.",
         [["Cilindro Doble Efecto", "1A (Compuerta)", "Actuador de apertura de tolva dosificadora."],
          ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribuidora de ciclos rápidos alternados."],
          ["Sensores de Posición", "a0, a1", "Límites cinemáticos de oscilación."],
          ["Contador Eléctrico", "C1 (Preset = 5)", "Módulo contador de impulsos decrecientes."],
          ["Piloto Verde Lote", "L_Verde", "Indicador de fin de paquete de 5 dosificaciones."]],
         "La compuerta oscila de forma autónoma gracias al bucle formado por a0 y a1. Cada avance registrado por a1 decrementa una unidad en el contador C1. Al alcanzar el valor cero, el contacto interno normalmente cerrado de C1 se abre, interrumpiendo la alimentación del lazo oscilador, mientras que su contacto normalmente abierto energiza el piloto L_Verde. La máquina permanece inmóvil hasta que el operador oprime el botón de Reset manual."),

        ("Reto 6: Doble Barrera de Seguridad Fotoeléctrica (Guillotina)",
         "Máquina de corte y cizallado donde el descenso de la cuchilla exige que dos cortinas ópticas independientes se encuentren sin obstrucción; si un operario invade el haz, la cuchilla debe retraerse de inmediato.",
         "reto6.png", "guia2_reto6_grafica.png",
         "Figura 2.15. Esquema de guillotina con cortinas fotoeléctricas redundantes de seguridad (reto6.ct).",
         "Figura 2.16. Diagrama de estado temporal de corte y repliegue instantáneo ante intrusión óptica.",
         [["Cilindro Doble Efecto", "1A (Cuchilla)", "Actuador mecánico de cizallado."],
          ["Barrera Fotoeléctrica 1", "B1 (NC)", "Cortina óptica perimetral exterior."],
          ["Barrera Fotoeléctrica 2", "B2 (NC)", "Cortina óptica de proximidad al punto de corte."],
          ["Válvula 5/2 Monoestable", "V1 (Y1)", "Distribuidora con retorno por muelle mecánico."],
          ["Relé de Seguridad", "K_Safe", "Lógica de enclavamiento supervisada."]],
         "Ambas barreras ópticas poseen contactos normalmente cerrados conectados en serie estricta en el circuito de alimentación del solenoide Y1. La condición de descenso es Y1 = Marcha · B1 · B2. Si cualquier objeto interrumpe el haz de luz de B1 o B2 durante el movimiento descendente, se desenergiza instantáneamente Y1 y el resorte mecánico empuja la corredera, replegando la cuchilla a la posición superior antes de que pueda ocurrir cualquier daño personal."),

        ("Reto 7: Transferencia Sincronizada de Dos Cilindros (A+ B+ B- A-)",
         "Celda de manufactura donde el cilindro A traslada una pieza desde el almacén hasta la prensa, el cilindro B desciende a conformarla, B se retira y finalmente A retorna a buscar otra unidad.",
         "reto7.png", "guia2_reto7_grafica.png",
         "Figura 2.17. Esquema secuencial bi-cilíndrico A+ B+ B- A- con eliminación de solape (reto7.ct).",
         "Figura 2.18. Diagrama de estado temporal de movimientos coordinados y relés de fase K1 a K4.",
         [["Cilindro Transferencia", "1A (A)", "Cilindro horizontal de avance de piezas."],
          ["Cilindro Troquel", "2A (B)", "Cilindro vertical de prensado."],
          ["Sensores de Posición", "a0, a1, b0, b1", "Transductores magnéticos de fin de carrera."],
          ["Relés de Fase Auxiliares", "K1, K2, K3, K4", "Etapas lógicas de secuencia sin colisión de señales."]],
         "La secuencia A+ B+ B- A- presenta inversión en el actuador B mientras A continúa extendido, lo que en sistemas cableados simples genera solape de señales neumáticas o eléctricas. Para eliminar este conflicto, se implementa una estructura en cascada con cuatro relés de memoria (K1 a K4). Cada relé habilita exclusivamente la fase activa y anula la anterior, garantizando un flujo determinista y libre de bloqueos."),

        ("Reto 8: Sistema de Alarma por Atasco de Cilindro (Watchdog 3 s)",
         "Mecanismo de alimentación que cuenta con un temporizador de vigilancia (Watchdog) de 3 segundos; si el cilindro no alcanza la cota a1 antes del tiempo límite por atasco mecánico, se activa una sirena y luz roja.",
         "reto8.png", "guia2_reto8_grafica.png",
         "Figura 2.19. Esquema de supervisión temporal de atasco con temporizador Watchdog de 3 s (reto8.ct).",
         "Figura 2.20. Diagrama de estado temporal de detección de atasco en 45 mm y disparo de alarma.",
         [["Cilindro Doble Efecto", "1A (Empujador)", "Actuador lineal de avance."],
          ["Sensor Final de Carrera", "a1 (100 mm)", "Confirmación de carrera completada."],
          ["Temporizador Watchdog", "T_WD (3 s)", "Relé supervisor de tiempo de tránsito."],
          ["Relé de Alarma Falla", "K_Falla", "Enclavamiento de señal de atasco."],
          ["Baliza Óptica Roja", "L_Roja", "Señalización visible de alarma de falla técnica."]],
         "En condiciones normales, el recorrido nominal de 0 a 100 mm toma 1,5 segundos, tiempo en el cual el vástago toca a1 y resetea el temporizador de supervisión T_WD. Si ocurre un obstáculo mecánico y el vástago se detiene (por ejemplo en 45 mm), a1 nunca se activa; al transcurrir los 3 segundos de margen, el temporizador T_WD agota su cuenta y cierra su contacto sobre K_Falla, enclavando la luz roja y cancelando la alimentación de la válvula de avance."),

        ("Reto 9: Enfriamiento Temporizado de Piezas Estampadas",
         "Prensa de moldeo donde, inmediatamente después de que el troquel retorna a su posición de reposo a0, se activa automáticamente una tobera de soplado de aire comprimido durante 6 segundos para refrigerar la matriz.",
         "reto9.png", "guia2_reto9_grafica.png",
         "Figura 2.21. Esquema de soplado y enfriamiento neumático de 6 segundos tras retorno (reto9.ct).",
         "Figura 2.22. Diagrama de estado temporal de retorno a a0 y soplado activo por tobera durante 6 s.",
         [["Cilindro Doble Efecto", "1A (Prensa)", "Actuador de estampado térmico."],
          ["Sensor Reposo a0", "a0 (0 mm)", "Detector de posición de repliegue total."],
          ["Electroválvula Tobera", "V_Sop (Y2)", "Válvula 2/2 de alto caudal para soplado."],
          ["Temporizador TON Soplado", "T_Cool (6 s)", "Relé de temporización de soplado activo por 6 s."]],
         "La lógica del enfriamiento responde a una conmutación por evento de retorno: al tocar la cota a0, se activa la bobina de la electroválvula de soplado Y2 y simultáneamente se inicia la cuenta del temporizador T_Cool ajustado a 6 segundos. Durante este intervalo, una tobera dirige un chorro de aire a alta velocidad hacia la pieza para disipar el calor latente. Al finalizar los 6 s, T_Cool desconecta Y2, concluyendo la maniobra."),

        ("Reto 10: Control de Flujo con Pausa por Sensor Capacitivo",
         "Cinta de transporte y transferencia donde la presencia de piezas plásticas detectadas por un sensor capacitivo impone una parada de reposo de 2 segundos para inspección antes de autorizar la eyección.",
         "reto10.png", "guia2_reto10_grafica.png",
         "Figura 2.23. Esquema con sensor capacitivo y pausa condicional de 2 segundos (reto10.ct).",
         "Figura 2.24. Diagrama de estado temporal de detección de polímero, pausa de 2 s y posterior empuje.",
         [["Cilindro Doble Efecto", "1A (Transferidor)", "Actuador de desvío de piezas seleccionadas."],
          ["Sensor Capacitivo", "B_Cap (Plásticos)", "Transductor dieléctrico para detección de polímeros."],
          ["Temporizador TON Pausa", "T_Pausa (2 s)", "Relé de retención de 2 segundos para inspección."],
          ["Válvula 5/2 Monoestable", "V1 (Y1)", "Distribuidora de eyección neumática."]],
         "A diferencia de los sensores inductivos que reaccionan únicamente a pérdidas electromagnéticas en metales, el sensor capacitivo B_Cap detecta variaciones en la permitividad dieléctrica producidas por materiales no ferrosos como polímeros, líquidos y cerámicas. La detección de plástico energiza el temporizador T_Pausa durante 2 s, tras lo cual se habilita el avance del cilindro 1A.")
    ]

    for title, desc, img_sch, img_grf, cap_sch, cap_grf, tbl_rows, anal_txt in g2_retos:
        add_heading_3(title)
        add_p(desc, bold_prefix="Planteamiento Operativo: ")
        add_table_data(["Componente", "Designación", "Función en el Sistema"], tbl_rows)
        add_p(anal_txt, bold_prefix="Análisis de Ingeniería y Principio Físico: ")
        add_image_figure(os.path.join(cap_dir, "Guia2", img_sch), cap_sch)
        add_image_figure(os.path.join(graf_dir, img_grf), cap_grf)

    # =============================================================
    # CUERPO DEL INFORME: GUÍA 3
    # =============================================================
    add_heading_1("3. GUÍA 3: SIMULACIÓN DE SISTEMAS NEUMÁTICOS, HIDRÁULICOS Y ELECTRONEUMÁTICOS (15 CASOS INDUSTRIALES)")
    add_p(
        "La tercera etapa consolida 15 casos prácticos avanzados organizados en tres módulos tecnológicos: Neumática Industrial Básica y de Potencia (Parte 1), Sistemas Oleohidráulicos de Alta Presión (Parte 2), y Lógica Electroneumática Cableada e Interfaces Digitales (Parte 3).",
        bold_prefix="Estructura de la Guía 3: "
    )

    add_heading_2("3.1. Parte 1: Sistemas Neumáticos (Circuitos y Mandos Industriales)")

    g3_p1 = [
        ("Ejercicio 1: Puerta de Autobús Seguro (Lógica AND / Válvula de Simultaneidad)",
         "Sistema de apertura de compuerta vehicular que exige que el freno de estacionamiento se encuentre accionado y que el conductor presione el botón de apertura para permitir el paso.",
         "ejercicio1.png", "guia3_ejercicio1_grafica.png",
         "Figura 3.1. Esquema neumático de puerta de autobús con válvula de simultaneidad (ejercicio1.ct).",
         "Figura 3.2. Diagrama de estado temporal de apertura condicional de puerta con enclavamiento de freno.",
         [["Cilindro Doble Efecto", "1A (Puerta)", "Actuador mecánico de las compuertas de acceso."],
          ["Válvula de Simultaneidad", "V_AND", "Elemento neumático de doble pilotaje para lógica AND."],
          ["Válvula Freno Mano", "S2 (Freno)", "Válvula 3/2 de palanca con enclavamiento mecánico."],
          ["Pulsador Conductor", "S1 (Apertura)", "Válvula 3/2 de botón pulsador con retorno por muelle."],
          ["Válvula 5/2 Biestable", "V1", "Distribuidora neumática principal de potencia."]],
         "La válvula de simultaneidad mecánica posee un núcleo móvil con dos asientos opuestos. Si solo ingresa presión por una de las entradas, el émbolo sella la salida impidiendo cualquier escape. Únicamente cuando ambas entradas (S1 y S2) reciben presión simultánea, las presiones se equilibran y el flujo pasa hacia el pilotaje 14 de la válvula 5/2 principal, expandiendo el actuador 1A para abrir la puerta de manera 100% segura."),

        ("Ejercicio 2: Marcadora de Piezas (Control Cinemático por Regulación en Escape)",
         "Troqueladora neumática de estampado donde el avance debe realizarse a velocidad lenta y perfectamente constante para transferir tinta o cuño, mientras que el retorno debe ser rápido.",
         "ejercicio2.png", "guia3_ejercicio2_grafica.png",
         "Figura 3.3. Esquema de marcadora con válvula reguladora unidireccional en escape (ejercicio2.ct).",
         "Figura 3.4. Diagrama de estado cinemático mostrando avance a velocidad regulada y retorno rápido.",
         [["Cilindro Doble Efecto", "1A (Marcadora)", "Actuador lineal de estampación."],
          ["Estranguladora Antirretorno", "R_Esc", "Válvula de regulación montada en el escape delantero."],
          ["Válvula 5/2 Monoestable", "V1 (Y1)", "Distribuidora pilotada por solenoide."],
          ["Manómetro Diferencial", "M1, M2", "Medición de caída de presión en ambas cámaras."]],
         "En sistemas neumáticos, la compresibilidad del aire provoca tirones si se regula el caudal a la entrada. Al aplicar la regulación en el escape (meter-out), se genera un 'colchón' hidrodinámico de contrapresión en la cámara delantera que estabiliza el avance del émbolo independientemente de las fluctuaciones de carga mecánica, logrando una velocidad cinemática perfectamente homogénea."),

        ("Ejercicio 3: Tolva de Descarga Rápida (Válvula de Escape Rápido)",
         "Compuerta pesada de vertido de granos que debe abrirse en una fracción de segundo ante una señal de emergencia para desahogar silos industriales sin provocar atascamientos.",
         "ejercicio3.png", "guia3_ejercicio3_grafica.png",
         "Figura 3.5. Esquema de tolva con válvula de escape rápido montada sobre el cilindro (ejercicio3.ct).",
         "Figura 3.6. Diagrama de estado temporal de descarga brusca con caudal evacuado en pico.",
         [["Cilindro Doble Efecto", "1A (Compuerta)", "Actuador de compuerta de tolva de descarga."],
          ["Válvula Escape Rápido", "V_QR", "Elemento de venteo inmediato directo a atmósfera."],
          ["Válvula 5/2 Neumática", "V1", "Distribuidora de potencia de mando."],
          ["Silenciador Industrial", "S_Sil", "Atenuador acústico de descompresión violenta."]],
         "La válvula de escape rápido se rosca directamente en la toma de conexión de la cámara del actuador. Al conmutar la orden de descompresión, la presión interna empuja el labio de obturación sellando la línea que va hacia la válvula distribuidora y abriendo un orificio masivo hacia la atmósfera. Esto elimina la resistencia viscosa de las mangueras, reduciendo el tiempo de evacuación de 1,4 s a solo 0,25 s."),

        ("Ejercicio 4: Estampadora de Chapa con Retorno Automático por Rodillo Mecánico",
         "Prensa de conformado donde el operador ordena el avance manual y un rodillo palpador mecánico ubicado en el extremo de carrera invierte la marcha automáticamente.",
         "ejercicio4.png", "guia3_ejercicio4_grafica.png",
         "Figura 3.7. Esquema con final de carrera neumático 3/2 de rodillo mecánico (ejercicio4.ct).",
         "Figura 3.8. Diagrama de estado temporal de avance manual y disparo autónomo del rodillo a1.",
         [["Cilindro Doble Efecto", "1A (Prensa)", "Actuador de prensado de láminas metálicas."],
          ["Válvula 3/2 por Rodillo", "a1", "Transductor mecánico de contacto con retorno por resorte."],
          ["Válvula 5/2 Biestable", "V1", "Memoria neumática de mando biestable por presión."],
          ["Pulsador Manual 3/2", "S_Start", "Iniciador del ciclo de troquelado."]],
         "El pulsador S_Start envía un pulso neumático a la lumbrera 14 de la válvula 5/2, conmutándola hacia el avance. Al finalizar la carrera, la leva del vástago acciona físicamente el rodillo de la válvula 3/2 a1, la cual inyecta aire de pilotaje a la lumbrera 12 opuesta de la válvula 5/2. Esto resetea la posición de la corredera e inicia el retroceso inmediato a la cota cero."),

        ("Ejercicio 5: Sistema de Enclavamiento Neumático y Seguridad Bi-manual",
         "Prensa de alta tonelada métrica con circuito de seguridad neumático puro con enclavamiento y mando bimanual estricto para evitar atrapamientos mecánicos.",
         "ejercicio5_el_segundo_peor_ejercicio.png", "guia3_ejercicio5_el_segundo_peor_ejercicio_grafica.png",
         "Figura 3.9. Esquema de seguridad bimanual neumática con enclavamiento (ejercicio5.ct).",
         "Figura 3.10. Diagrama de estado temporal mostrando presiones en cámaras y seguridad bimanual.",
         [["Cilindro Doble Efecto", "1A (Prensa Pesada)", "Actuador de troquelado de alta capacidad."],
          ["Módulo Bimanual", "V_Bim", "Bloque de seguridad neumático con control de simultaneidad."],
          ["Válvula de Bloqueo", "V_Lock", "Elemento de retención ante despresurización súbita."],
          ["Pulsadores Neumáticos", "S1, S2", "Entradas físicas separadas para ambas manos."]],
         "El módulo bimanual exige que ambos pulsadores sean oprimidos dentro de una ventana temporal estricta menor a 0,5 segundos. Si un operario bloquea un pulsador con una cuña o presiona uno primero y el otro después, el aire se desvía a escape interno y el sistema se bloquea. Esto cumple con los requisitos de la norma europea EN 574 de seguridad en maquinaria.")
    ]

    for title, desc, img_sch, img_grf, cap_sch, cap_grf, tbl_rows, anal_txt in g3_p1:
        add_heading_3(title)
        add_p(desc, bold_prefix="Planteamiento del Caso: ")
        add_table_data(["Componente", "Designación", "Función en el Sistema"], tbl_rows)
        add_p(anal_txt, bold_prefix="Análisis de Ingeniería y Principio Físico: ")
        add_image_figure(os.path.join(cap_dir, "Guia3", img_sch), cap_sch)
        add_image_figure(os.path.join(graf_dir, img_grf), cap_grf)

    add_heading_2("3.2. Parte 2: Sistemas Hidráulicos (Alta Presión y Control de Potencia)")

    g3_p2 = [
        ("Ejercicio 6: Prensa Hidráulica de Reciclaje (Manejo de Excepciones por Presión)",
         "Prensa de compactación de chatarra y plástico PET de gran tonelaje donde el bloqueo del émbolo ante materiales incompresibles debe disipar el caudal sin dañar la bomba.",
         "guia3_ejercicio6_grafica.png",
         "Figura 3.11. Diagrama de estado temporal mostrando presión escalando a 180 bar y apertura de alivio.",
         [["Grupo Motobomba", "Bomba", "Suministro de caudal constante de 30 L/min a 150 bar nominales."],
          ["Válvula de Alivio", "V_Alivio", "Válvula limitadora de presión tarada a 180 bar para desvío a tanque."],
          ["Válvula 4/3 Centro Cerrado", "V1", "Distribuidora hidráulica de maniobra y parada intermedia."],
          ["Cilindro Hidráulico", "1A (Prensa)", "Actuador de gran tonelaje de compactación."]],
         "Al bloquearse mecánicamente el vástago contra una masa rígida, el caudal volumétrico de avance cae a cero (Q = 0). Dado que el aceite es prácticamente incompresible (módulo de compresibilidad bulk de 1,5 a 2,0 GPa), la presión escala de inmediato hasta los 180 bar, venciendo el resorte de la válvula de alivio y derivando los 30 L/min directamente hacia el tanque. La potencia calorífica instantánea disipada es P = Q · delta_p = (0,0005 m³/s) · (18 · 10⁶ Pa) = 9000 W (9,0 kW). Esta válvula actúa exactamente como un bloque 'try-catch' físico ante excepciones cinemáticas."),

        ("Ejercicio 7: Elevador de Vehículos de Taller (Lógica de Bloqueo Tolerante a Fallos)",
         "Elevador vertical para automóviles que debe sostener de manera totalmente estanca una carga suspendida de 2 toneladas aunque se produzca una rotura de manguera o corte eléctrico.",
         "guia3_ejercicio7_grafica.png",
         "Figura 3.12. Diagrama de estado temporal de elevación, sostenimiento estanco y descenso pilotado.",
         [["Cilindro Hidráulico", "1A (Elevador)", "Actuador con carga suspendida de 2000 kg."],
          ["Antirretorno Pilotado", "V_CheckPilot", "Válvula de bloqueo estanco con asiento cónico sin fugas."],
          ["Válvula 4/3 Tandem", "V1", "Distribuidora que recircula la bomba a tanque en neutro."],
          ["Línea de Pilotaje X", "Línea X", "Señal hidráulica que desbloquea mecánicamente la retención."]],
         "Las válvulas distribuidoras convencionales poseen correderas con holgura de fabricación de 5 a 10 micras, lo que genera fugas internas que provocarían la caída lenta del vehículo (deriva hidrostática). Al intercalar una válvula antirretorno pilotada de asiento cónico en la base del cilindro, la carga queda herméticamente sellada con cero fugas. El descenso solo es posible cuando se envía presión explícita a través de la línea piloto X para empujar el pistón de desbloqueo."),

        ("Ejercicio 8: Dobladora de Tubos (Sistemas de Control de Velocidad Constante)",
         "Máquina curvadora de tubos donde el mandril formador debe mantener una velocidad rigurosamente constante para evitar arrugas o fracturas aunque la dureza del acero varíe en la carrera.",
         "guia3_ejercicio8_grafica.png",
         "Figura 3.13. Diagrama de estado temporal de velocidad lineal uniforme frente a carga resistente variable.",
         [["Cilindro Hidráulico", "1A (Dobladora)", "Actuador lineal de curvado en frío."],
          ["Estrangulador Simple", "R_Simple", "Orificio convencional donde el caudal depende de la raíz de delta_p."],
          ["Reguladora 2 Vías Compensada", "V_Comp", "Válvula con compensador de balancín hidrostático integrado."],
          ["Carga Mecánica Variable", "F_Carga", "Incremento repentino de resistencia a mitad de carrera."]],
         "En un orificio simple, el caudal responde a la ecuación de Torricelli Q = C_d · A · sqrt(2 · delta_p / rho). Si la carga mecánica aumenta, la presión aguas abajo sube, delta_p cae y el vástago se frena bruscamente. En la válvula reguladora de 2 vías con compensación de presión, un balancín hidrostático interno ajusta automáticamente su estrangulación para mantener delta_p estrictamente constante a través del orificio medidor, logrando una velocidad perfectamente lineal independiente de la carga exterior."),

        ("Ejercicio 9: Prensa de Forja Automática (Optimización vía Circuito Regenerativo)",
         "Prensa pesada donde se busca duplicar la velocidad de aproximación en vacío y conmutar a fuerza máxima de prensado sin necesidad de sobredimensionar la bomba hidráulica.",
         "guia3_ejercicio9_grafica.png",
         "Figura 3.14. Diagrama de estado temporal comparando modo regenerativo rápido y modo de fuerza máxima.",
         [["Cilindro Diferencial", "1A (Prensa)", "Cilindro con relación de áreas 2:1 (A_émbolo = 2 · A_vástago)."],
          ["Válvula Regenerativa", "V_Regen", "Línea que recircula el aceite de la cámara vástago hacia el émbolo."],
          ["Válvula Antirretorno", "V_Descarga", "Vía de descarga al tanque para la etapa de alta presión."],
          ["Sensor de Carga / Fin", "SP_Forja", "Conmutador entre fase de aproximación y conformación."]],
         "En modo regenerativo, ambas cámaras del cilindro reciben simultáneamente la presión de la bomba. Debido a la diferencia de áreas, existe una fuerza resultante hacia adelante y el aceite expulsado de la cámara delantera no va al tanque, sino que se suma al caudal suministrado por la bomba: Q_total = Q_bomba + Q_retorno. Esto duplica la velocidad v = Q_bomba / A_vástago. Al contactar la pieza, la válvula conmuta la cámara delantera a tanque, logrando la fuerza máxima F = p · A_émbolo."),

        ("Ejercicio 10: Brazo de Excavadora (Control Secuencial por Umbrales de Presión)",
         "Mecanismo de maquinaria amarilla donde el cilindro del brazo debe descender libremente y, al contactar el terreno rocoso y subir la presión, desviar automáticamente el flujo hacia la cuchara excavadora.",
         "guia3_ejercicio10_grafica.png",
         "Figura 3.15. Diagrama de estado temporal mostrando secuencia coordinada entre brazo y cuchara.",
         [["Cilindro 1 (Brazo)", "1A", "Actuador primario de descenso de la pluma."],
          ["Cilindro 2 (Cuchara)", "2A", "Actuador secundario subordinado de penetración en tierra."],
          ["Válvula de Secuencia", "V_Sec (80 bar)", "Válvula normalmente cerrada con pilotaje directo calibrada a 80 bar."],
          ["Distribuidora 4/3", "V1", "Válvula principal de centro tándem accionada por joystick."]],
         "Durante el descenso en el aire, la resistencia es baja y la presión en el circuito del brazo apenas alcanza 25 bar, valor insuficiente para abrir la válvula de secuencia calibrada a 80 bar. Cuando la cuchara choca contra la superficie terrestre, el movimiento del brazo se detiene y la presión se eleva bruscamente por encima de 80 bar, comprimiendo el resorte de la válvula de secuencia y abriendo el paso de aceite hacia el cilindro de la cuchara 2A.")
    ]

    for title, desc, img_grf, cap_grf, tbl_rows, anal_txt in g3_p2:
        add_heading_3(title)
        add_p(desc, bold_prefix="Planteamiento del Caso: ")
        add_table_data(["Componente", "Designación", "Función en el Sistema"], tbl_rows)
        add_p(anal_txt, bold_prefix="Análisis de Ingeniería y Principio Físico: ")
        add_image_figure(os.path.join(graf_dir, img_grf), cap_grf)

    add_heading_2("3.3. Parte 3: Sistemas Electroneumáticos (Lógica Cableada e Interfaces Digitales)")

    g3_p3 = [
        ("Ejercicio 11: Dosificador de Embotelladora (Mando Indirecto y Aislamiento Eléctrico)",
         "Estación de taponado de bebidas donde un sensor óptico detecta el frasco y excita un relé intermedio para aislar la electrónica del solenoide de potencia de 24 V.",
         "ejercicio11.png", "guia3_ejercicio11_grafica.png",
         "Figura 3.16. Esquema electroneumático de dosificador con relé de aislamiento (ejercicio11.ct).",
         "Figura 3.17. Diagrama de estado temporal de detección de botella, energización de K1 y tapado.",
         [["Cilindro Doble Efecto", "1A (Tapador)", "Actuador de prensado del tapón corona."],
          ["Sensor Fotoeléctrico", "B1 (Óptico)", "Transductor NPN/PNP de paso de botellas."],
          ["Relé Intermedio", "K1 (24 V)", "Elemento de desacoplamiento galvánico de mando."],
          ["Electroválvula 5/2", "V1 (Y1)", "Válvula solenoide monoestable con retorno por muelle."]],
         "Las bobinas de las electroválvulas son cargas fuertemente inductivas que, al desconectarse, generan transitorios de sobretensión e interferencias electromagnéticas (EMI) debido a la ley de Faraday v = -L · di/dt. El mando indirecto a través de un relé auxiliar K1 garantiza el aislamiento galvánico absoluto entre el circuito sensorial delicado y la etapa de potencia de los actuadores."),

        ("Ejercicio 12: Clasificador de Paquetes (Discriminación por Sensores Inductivos)",
         "Mecanismo de desvío sobre cinta transportadora que analiza paquetes y activa un pistón desviador únicamente ante paquetes que contienen componentes metálicos.",
         "ejercicio12.png", "guia3_ejercicio12_grafica.png",
         "Figura 3.18. Esquema clasificador con sensor inductivo y relé de retención (ejercicio12.ct).",
         "Figura 3.19. Diagrama de estado temporal mostrando desvío exclusivo de contenedores metálicos.",
         [["Cilindro Doble Efecto", "1A (Desviador)", "Actuador de transferencia transversal de paquetes."],
          ["Sensor Inductivo", "B1 (Metal)", "Oscilador LC con detección de pérdidas por corrientes parásitas."],
          ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribuidora de dos bobinas."],
          ["Final de Carrera", "a1 (100 mm)", "Detector de final de desvío para retroceso."]],
         "El sensor de proximidad inductivo incorpora un circuito oscilador LC interno. Cuando un paquete metálico se aproxima al campo oscilante de alta frecuencia, se inducen corrientes parásitas en el metal que atenúan la amplitud de la oscilación. Un circuito disparador Schmitt trigger interno detecta esta caída y satura un transistor de salida a 24 V, activando el solenoide Y1."),

        ("Ejercicio 13: Prensa con Retención de Presión Temporizada (Temporizador TON Electroneumático)",
         "Prensa de remachado que requiere mantener la fuerza en el fondo de carrera durante 3,5 segundos para asentar el remache, retornando automáticamente al cumplirse el tiempo.",
         "ejercicio13.png", "guia3_ejercicio13_grafica.png",
         "Figura 3.20. Esquema con temporizador electrónico TON de 3,5 segundos (ejercicio13.ct).",
         "Figura 3.21. Diagrama de estado temporal de avance, sostenimiento por 3,5 s y descompresión.",
         [["Cilindro Doble Efecto", "1A (Prensa)", "Actuador de conformado de remaches."],
          ["Sensor Magnético", "a1 (100 mm)", "Confirmación de penetración completa."],
          ["Temporizador Electrónico", "K_TON (3,5 s)", "Relé con retardo a la conexión calibrado a 3,5 s."],
          ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribuidora biestable para avance y retorno."]],
         "A diferencia de los temporizadores neumáticos antiguos (que dependían de cámaras de aire y orificios de fuga susceptibles a la temperatura ambiente), los temporizadores electrónicos industriales emplean circuitos osciladores RC de precisión o microcontroladores de estado sólido integrados. Esto garantiza que el tiempo de remachado se conserve con una precisión del 0,1%."),

        ("Ejercicio 14: Transferencia de Cajas (Secuencia Coordinada A+ B+ A- B-)",
         "Celda de embalaje coordinada donde el cilindro A empuja la caja a la plataforma, el cilindro B la levanta, el cilindro A retorna y finalmente el cilindro B desciende a reposo.",
         "ejercicio14.png", "guia3_ejercicio14_grafica.png",
         "Figura 3.22. Esquema electroneumático secuencial A+ B+ A- B- (ejercicio14.ct).",
         "Figura 3.23. Diagrama de estado temporal de las cuatro fases cinemáticas coordinadas.",
         [["Cilindro A (Empujador)", "1A", "Primer actuador horizontal de transferencia."],
          ["Cilindro B (Elevador)", "2A", "Segundo actuador vertical de elevación."],
          ["Sensores Magnéticos", "a0, a1, b0, b1", "Marcas magnéticas para cada fase."],
          ["Electroválvulas 5/2", "V1, V2", "Válvulas biestables comandadas por solenoides Y1 a Y4."]],
         "La secuencia A+ B+ A- B- se modela formalmente como una máquina de estados finitos (FSM) de cuatro transiciones deterministas: Estado 1: Pulsador Start excita Y1 (A+); Estado 2: a1 excita Y3 (B+); Estado 3: b1 excita Y2 (A-); Estado 4: a0 excita Y4 (B-). Al tocar b0 se cierra el ciclo, asegurando que ningún movimiento comience hasta que el actuador precedente haya completado su cota física con total confirmación sensorial."),

        ("Ejercicio 15: Marcadora de Piezas por Lote (Lógica de Conteo con Bucle Finito C1 = 4)",
         "Grabadora de números de serie que oscila en vaivén continuo sobre las piezas y debe detenerse de forma estricta al completar un lote de exactamente 4 piezas con luz de aviso.",
         "ejercicio15.png", "guia3_ejercicio15_grafica.png",
         "Figura 3.24. Esquema con contador electromecánico configurado a preset de 4 (ejercicio15.ct).",
         "Figura 3.25. Diagrama de estado temporal del bucle finito con 4 grabados y parada final.",
         [["Cilindro Doble Efecto", "1A (Grabadora)", "Actuador de impacto rápido de marcado."],
          ["Electroválvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribuidora de vaivén de alta frecuencia."],
          ["Sensores de Posición", "a0, a1", "Marcas magnéticas para oscilación continua."],
          ["Contador Eléctrico", "C1 (Preset = 4)", "Contador decreciente de impulsos."],
          ["Luz Testigo Fin Lote", "L_Lote", "Indicador visible de lote completado a 24 V."],
          ["Pulsador de Reset", "S_Reset", "Restablecimiento manual del acumulador a 4."]],
         "El contador C1 es la materialización en hardware cableado de un bucle de control 'for i = 0 to 3'. Cada pulso recibido desde el sensor a0 decrementa el acumulador; al llegar a cero, se abre el contacto NC que alimenta la marcha, interrumpiendo la oscilación y cerrando el contacto NA hacia la baliza L_Lote. El sistema permanece bloqueado hasta que el operario pulsa S_Reset para reiniciar el lote.")
    ]

    for title, desc, img_sch, img_grf, cap_sch, cap_grf, tbl_rows, anal_txt in g3_p3:
        add_heading_3(title)
        add_p(desc, bold_prefix="Planteamiento del Caso: ")
        add_table_data(["Componente", "Designación", "Función en el Sistema"], tbl_rows)
        add_p(anal_txt, bold_prefix="Análisis de Ingeniería y Principio Físico: ")
        add_image_figure(os.path.join(cap_dir, "Guia3", img_sch), cap_sch)
        add_image_figure(os.path.join(graf_dir, img_grf), cap_grf)

    # =============================================================
    # CONCLUSIONES GENERALES
    # =============================================================
    add_heading_1("4. CONCLUSIONES GENERALES Y ANÁLISIS DE INGENIERÍA")
    add_p(
        "El desarrollo integral de las 35 experiencias de simulación contenidas en las Guías 1, 2 y 3 consolida la formación del Ingeniero de Sistemas en el modelado y verificación de sistemas ciberfísicos e industriales. A través de la simulación computacional en Festo FluidSIM, se comprobó que las decisiones arquitectónicas tomadas a nivel del software y de la lógica cableada tienen un impacto directo e inmediato en la estabilidad cinemática, la seguridad operativa y el rendimiento termodinámico de las máquinas de potencia.",
        bold_prefix="Síntesis Tecnológica: "
    )
    add_p(
        "Se constató experimentalmente que el diseño estructurado mediante máquinas de estados finitos y métodos en cascada elimina en su totalidad los problemas de solape de señales y deadlocks en actuadores acoplados, permitiendo que secuencias complejas como A+ B+ B- A- o bucles oscilantes se ejecuten con determinismo matemático estricto. Asimismo, la incorporación de transductores industriales especializados (ópticos, inductivos y capacitivos) habilita la toma de decisiones basada en eventos físicos reales, garantizando que procesos críticos como la selección de materiales, el sellado hermético y la dosificación controlada operen con tolerancias milimétricas.",
        bold_prefix="Validación de Métodos de Control: "
    )
    add_p(
        "Finalmente, la integración de protocolos de seguridad activa —tales como mandos bimanuales certificados bajo normas EN 574, válvulas de alivio para manejo de excepciones barométricas en sistemas oleohidráulicos incompresibles, válvulas antirretorno pilotadas para tolerancia a fallos en cargas suspendidas y temporizadores de vigilancia tipo Watchdog para detección de atascos mecánicos— demuestra que la ingeniería de sistemas moderna debe concebir el control como una disciplina de misión crítica, donde la confiabilidad del código y la robustez del hardware previenen accidentes industriales catastróficos.",
        bold_prefix="Criterios de Seguridad Industrial: "
    )

    # SALTO DE PÁGINA: LA BIBLIOGRAFÍA QUEDA EN SU PÁGINA EXCLUSIVA
    doc.add_page_break()

    # =============================================================
    # REFERENCIAS BIBLIOGRÁFICAS (FORMATO APA 7.ª EDICIÓN)
    # =============================================================
    add_heading_1("REFERENCIAS BIBLIOGRÁFICAS")

    referencias = [
        ("Creus Solé, A. (2011). ", "Neumática e Hidráulica (2.ª ed.). Editorial Marcombo."),
        ("Festo Didactic. (2012). ", "FluidSIM 4: Neumática e Hidráulica - Manual del Usuario. Festo Didactic GmbH & Co. KG."),
        ("International Organization for Standardization. (2012). ", "Fluid power systems and components — Graphic symbols and circuit diagrams — Part 1: Graphic symbols for conventional use and data-processing applications (ISO Standard No. 1219-1:2012)."),
        ("International Organization for Standardization. (2012). ", "Fluid power systems and components — Graphic symbols and circuit diagrams — Part 2: Circuit diagrams (ISO Standard No. 1219-2:2012)."),
        ("International Electrotechnical Commission. (2013). ", "Programmable controllers — Part 3: Programming languages (IEC Standard No. 61131-3:2013)."),
        ("Kuo, B. C. (2009). ", "Sistemas de Control Automático (7.ª ed.). Pearson Educación / Prentice Hall."),
        ("Majumdar, S. R. (2001). ", "Pneumatic Systems: Principles and Maintenance. Tata McGraw-Hill Education."),
        ("Majumdar, S. R. (2002). ", "Oil Hydraulic Systems: Principles and Maintenance. Tata McGraw-Hill Education."),
        ("Ogata, K. (2010). ", "Ingeniería de Control Moderna (5.ª ed.). Pearson Prentice Hall."),
        ("Pinches, M. J., & Ashby, J. G. (1996). ", "Power Pneumatics. Prentice Hall."),
        ("Prede, G., & Scholz, D. (2002). ", "Electroneumática: Nivel Básico (TP 201). Festo Didactic GmbH & Co. KG."),
        ("Serrano Mira, J., Romero Subirón, F., Bruscas Bellido, G. M., & Sánchez Caballero, S. (2002). ", "Neumática e Hidráulica: Fundamentos y Diseño de Circuitos. Universitat Jaume I.")
    ]

    for prefix, body in referencias:
        p_ref = doc.add_paragraph()
        format_p(p_ref, space_before=4, space_after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        # Sangría francesa APA (hanging indent of 0.5 inches)
        p_ref.paragraph_format.left_indent = Inches(0.5)
        p_ref.paragraph_format.first_line_indent = Inches(-0.5)
        
        r1 = p_ref.add_run(prefix)
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(14)
        r1.font.bold = True
        r1.font.color.rgb = COLOR_BLACK
        
        r2 = p_ref.add_run(body)
        r2.font.name = 'Times New Roman'
        r2.font.size = Pt(14)
        r2.font.italic = False
        r2.font.color.rgb = COLOR_BLACK

    # Save to targets
    targets = [
        r"C:\Users\jr10p\Downloads\Informe_Laboratorio_Automatizacion_FluidSIM_Guias_1_2_y_3_REVISADO.docx",
        r"C:\Users\jr10p\Downloads\Informe_Laboratorio_Automatizacion_FluidSIM_Guias_1_2_y_3_CON_IMAGENES.docx",
        r"C:\Users\jr10p\Downloads\Informe_Laboratorio_Automatizacion_FluidSIM_Guias_1_2_y_3.docx",
        r"C:\Users\jr10p\source\repos\SIFTC\Informe_Laboratorio_Automatizacion_FluidSIM_Guias_1_2_y_3.docx"
    ]

    saved_paths = []
    for t in targets:
        try:
            doc.save(t)
            print(f"Master APA report successfully saved to: {t}")
            saved_paths.append(t)
        except Exception as e:
            print(f"Could not save to {t}: {e}")

    return saved_paths

if __name__ == "__main__":
    build_master_apa_report()
