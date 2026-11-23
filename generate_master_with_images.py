# -*- coding: utf-8 -*-
import os
from PIL import Image
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def generate_master_with_images():
    doc = docx.Document()
    
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(14)
    font.color.rgb = RGBColor(30, 30, 30)
    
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
            r_bold.font.color.rgb = RGBColor(20, 20, 20)
        r_text = p.add_run(text)
        r_text.font.name = 'Times New Roman'
        r_text.font.size = Pt(14)
        r_text.font.color.rgb = RGBColor(30, 30, 30)
        return p

    def add_heading_1(text):
        p = doc.add_paragraph()
        format_p(p, space_before=18, space_after=8, align=WD_ALIGN_PARAGRAPH.LEFT)
        r = p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(16)
        r.font.bold = True
        r.font.color.rgb = RGBColor(10, 40, 75)
        return p

    def add_heading_2(text):
        p = doc.add_paragraph()
        format_p(p, space_before=14, space_after=6, align=WD_ALIGN_PARAGRAPH.LEFT)
        r = p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(15)
        r.font.bold = True
        r.font.color.rgb = RGBColor(20, 60, 100)
        return p

    def add_heading_3(text):
        p = doc.add_paragraph()
        format_p(p, space_before=10, space_after=4, align=WD_ALIGN_PARAGRAPH.LEFT)
        r = p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(14)
        r.font.bold = True
        r.font.color.rgb = RGBColor(40, 70, 110)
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
        
        hdr_row = table.rows[0]
        trPr = hdr_row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
        
        for idx, title in enumerate(headers):
            cell = hdr_row.cells[idx]
            set_cell_background(cell, "D9D9D9")
            set_cell_margins(cell, top=140, bottom=140, left=160, right=160)
            p = cell.paragraphs[0]
            format_p(p, space_before=2, space_after=2, align=WD_ALIGN_PARAGRAPH.CENTER)
            r = p.add_run(title)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(13)
            r.font.bold = True
            r.font.color.rgb = RGBColor(20, 20, 20)

        for r_idx, row in enumerate(rows_data):
            row_elem = table.rows[r_idx + 1]
            for c_idx, val in enumerate(row):
                cell = row_elem.cells[c_idx]
                set_cell_margins(cell, top=120, bottom=120, left=160, right=160)
                if r_idx % 2 == 1:
                    set_cell_background(cell, "F2F2F2")
                else:
                    set_cell_background(cell, "FFFFFF")
                p = cell.paragraphs[0]
                align = WD_ALIGN_PARAGRAPH.LEFT if c_idx != 0 else WD_ALIGN_PARAGRAPH.CENTER
                format_p(p, space_before=2, space_after=2, align=align)
                r = p.add_run(str(val))
                r.font.name = 'Times New Roman'
                r.font.size = Pt(13)
                r.font.color.rgb = RGBColor(30, 30, 30)

        tblPr = table._tbl.tblPr
        tblBorders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="6" w:space="0" w:color="CCCCCC"/>'
            f'<w:left w:val="none"/>'
            f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="999999"/>'
            f'<w:right w:val="none"/>'
            f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E0E0E0"/>'
            f'<w:insideV w:val="none"/>'
            f'</w:tblBorders>'
        )
        tblPr.append(tblBorders)
        
        p_sp = doc.add_paragraph()
        format_p(p_sp, space_before=0, space_after=6)

    def add_image_or_placeholder(img_path, title, caption):
        if img_path and os.path.exists(img_path):
            p_img = doc.add_paragraph()
            format_p(p_img, space_before=10, space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
            run_img = p_img.add_run()
            try:
                with Image.open(img_path) as im:
                    iw, ih = im.size
                aspect = ih / float(iw) if iw > 0 else 1.0
                if aspect > 1.15:
                    run_img.add_picture(img_path, height=Inches(4.2))
                else:
                    run_img.add_picture(img_path, width=Inches(5.0))
            except Exception:
                run_img.add_picture(img_path, width=Inches(5.0))
            
            p_cap = doc.add_paragraph()
            format_p(p_cap, space_before=2, space_after=8, align=WD_ALIGN_PARAGRAPH.CENTER)
            r = p_cap.add_run(f"Figura: {caption}")
            r.font.name = 'Times New Roman'
            r.font.size = Pt(12)
            r.font.italic = True
            r.font.color.rgb = RGBColor(80, 80, 80)
        else:
            table = doc.add_table(rows=1, cols=1)
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            table.autofit = False
            cell = table.cell(0, 0)
            cell.width = Inches(6.5)
            set_cell_background(cell, "F8F9FA")
            set_cell_margins(cell, top=240, bottom=240, left=200, right=200)
            tcPr = cell._tc.get_or_add_tcPr()
            borders = parse_xml(
                f'<w:tcBorders {nsdecls("w")}>'
                f'<w:top w:val="single" w:sz="8" w:space="0" w:color="A0AEC0"/>'
                f'<w:left w:val="single" w:sz="8" w:space="0" w:color="A0AEC0"/>'
                f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="A0AEC0"/>'
                f'<w:right w:val="single" w:sz="8" w:space="0" w:color="A0AEC0"/>'
                f'</w:tcBorders>'
            )
            tcPr.append(borders)
            p = cell.paragraphs[0]
            format_p(p, space_before=6, space_after=2, align=WD_ALIGN_PARAGRAPH.CENTER)
            r1 = p.add_run(f"[{title.upper()}]")
            r1.font.name = 'Times New Roman'
            r1.font.size = Pt(13)
            r1.font.bold = True
            r1.font.color.rgb = RGBColor(40, 50, 70)
            p2 = cell.add_paragraph()
            format_p(p2, space_before=2, space_after=6, align=WD_ALIGN_PARAGRAPH.CENTER)
            r2 = p2.add_run(caption)
            r2.font.name = 'Times New Roman'
            r2.font.size = Pt(12)
            r2.font.italic = True
            r2.font.color.rgb = RGBColor(100, 110, 125)
            p_sp = doc.add_paragraph()
            format_p(p_sp, space_before=0, space_after=6)

    def add_state_graph_placeholder(title, caption):
        table = doc.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        cell = table.cell(0, 0)
        cell.width = Inches(6.5)
        set_cell_background(cell, "F8F9FA")
        set_cell_margins(cell, top=200, bottom=200, left=180, right=180)
        tcPr = cell._tc.get_or_add_tcPr()
        borders = parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
            f'<w:left w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
            f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
            f'<w:right w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
            f'</w:tcBorders>'
        )
        tcPr.append(borders)
        p = cell.paragraphs[0]
        format_p(p, space_before=4, space_after=2, align=WD_ALIGN_PARAGRAPH.CENTER)
        r1 = p.add_run(f"[{title.upper()}]")
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(12)
        r1.font.bold = True
        r1.font.color.rgb = RGBColor(60, 70, 90)
        p2 = cell.add_paragraph()
        format_p(p2, space_before=2, space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
        r2 = p2.add_run(caption)
        r2.font.name = 'Times New Roman'
        r2.font.size = Pt(11)
        r2.font.italic = True
        r2.font.color.rgb = RGBColor(120, 130, 140)
        p_sp = doc.add_paragraph()
        format_p(p_sp, space_before=0, space_after=6)

    # --------------------------
    # HEADER / PORTADA
    # --------------------------
    p_inst = doc.add_paragraph()
    format_p(p_inst, space_before=10, space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p_inst.add_run("UNIVERSIDAD POPULAR DEL CESAR\nFACULTAD DE INGENIERÍA DE SISTEMAS\nPROGRAMA DE INGENIERÍA DE SISTEMAS")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(15)
    r.font.bold = True
    r.font.color.rgb = RGBColor(15, 60, 40)

    p_doc = doc.add_paragraph()
    format_p(p_doc, space_before=14, space_after=6, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p_doc.add_run("INFORME MAESTRO DE LABORATORIO: SIMULACIÓN DE SISTEMAS NEUMÁTICOS, HIDRÁULICOS Y ELECTRONEUMÁTICOS EN FESTO FLUIDSIM\nCONSOLIDADO DE GUÍAS 1, 2 Y 3 CON DIAGRAMAS INTEGRADOS")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = RGBColor(10, 30, 60)

    p_meta = doc.add_paragraph()
    format_p(p_meta, space_before=6, space_after=18, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p_meta.add_run("Asignatura: Modelado y Simulación / Sistemas de Control Discreto\nDocente: Andrés René Perpiñán Reyes\nSoftware: Festo FluidSIM Pneumatics & Hydraulics")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(13)
    r.font.italic = True
    r.font.color.rgb = RGBColor(70, 70, 70)

    add_p(
        "El presente informe técnico maestro consolida el análisis de ingeniería, el modelado formal y la validación en simulación de los talleres prácticos correspondientes a la Guía 1 (Lógica de Fluidos y Mandos Neumáticos Básicos), Guía 2 (Sensores Industriales y Relevadores Temporizadores) y Guía 3 (Casos Industriales Avanzados de Sistemas Neumáticos, Hidráulicos y Electroneumáticos). A través del software Festo FluidSIM, se vinculan los conceptos abstractos de la ciencia de la computación —lógica booleana, máquinas de estado finito, control por eventos discretos, temporización síncrona, concurrencia y manejo físico de excepciones— con el comportamiento dinámico de los fluidos bajo presión. Cada ejercicio y reto se desglosa examinando su planteamiento operativo, su arquitectura de componentes, su lógica de conmutación matemática, su principio físico paso a paso y la resolución formal a los interrogantes de análisis ingenieril, integrando las capturas de los esquemas reales generados en simulación.",
        bold_prefix="Introducción y Alcance Global: "
    )

    cap_dir = r"C:\Users\jr10p\Downloads\Capturas_FluidSIM"

    # -------------------------------------------------------------
    # GUIA 1
    # -------------------------------------------------------------
    add_heading_1("1. GUÍA 1: AUTOMATIZACIÓN Y LÓGICA DE FLUIDOS (MODELADO Y SIMULACIÓN EN FLUIDSIM)")
    add_p("La primera etapa formativa introduce los principios de generación, tratamiento y distribución del aire comprimido, enfatizando la separación entre la capa de mando y la capa de potencia mecánica.", bold_prefix="Marco Conceptual: ")
    
    add_heading_2("1.1. Resumen de los Ejercicios Guiados Demostrativos 1 al 5")
    add_p("Se abordaron cinco montajes base: mando directo con cilindro de simple efecto y válvula 3/2 con retorno por resorte (Ejercicio 1); mando indirecto mediante pilotaje neumático desacoplando interfaz y potencia (Ejercicio 2); gobierno de cilindro de doble efecto con válvula 5/2 biestable (Ejercicio 3); control de velocidad cinemática por estrangulación en escape (Ejercicio 4); e introducción a la electroneumática a 24 V con relés y solenoides (Ejercicio 5).", bold_prefix="Fundamentos Guiados: ")
    add_image_or_placeholder(os.path.join(cap_dir, "Guia1", "ejercicios_guiados.png"), "Ejercicios Guiados 1 al 5", "Montaje general de los cinco ejercicios demostrativos en FluidSIM (ejercicios_guiados.ct).")

    add_heading_2("1.2. Batería de Retos Gamificados de Lógica de Fluidos")

    g1_retos = [
        ("Reto 1: El Puesto de Estampado Seguro (Lógica Booleana AND)",
         "Prensa industrial que requiere mando bimanual simultáneo estricto para descender la matriz sin riesgo de aplastamiento.",
         "reto1.png",
         "Circuito electroneumático de mando bimanual con pulsadores en serie (reto1.ct).",
         [["Cilindro Doble Efecto", "1A (Prensa)", "Accionamiento mecánico de troquelado."],
          ["Válvula 5/2 Monoestable", "V1 (Y1)", "Pilotaje eléctrico por solenoide y retorno por resorte."],
          ["Pulsadores NA en Serie", "S1, S2", "Entradas bimanuales para conjunción booleana."],
          ["Relé Auxiliar", "K1", "Cierre del circuito de potencia a 24 V."]],
         "La lógica responde a Y = S1 · S2. Al pulsar ambos botones simultáneamente, K1 se energiza y commuta Y1, desplazando el émbolo. Soltar cualquiera de ellos provoca el retorno inmediato por resorte mecánico."),
        
        ("Reto 2: Apertura de Puerta de Emergencia (Lógica Booleana OR)",
         "Compuerta de seguridad que debe abrirse indistintamente desde el panel local o desde la garita central.",
         "reto2.png",
         "Circuito de apertura multipunto con pulsadores en paralelo (reto2.ct).",
         [["Cilindro Doble Efecto", "1A (Compuerta)", "Apertura del portón de evacuación."],
          ["Válvula 5/2 Monoestable", "V1 (Y1)", "Distribuidora de apertura."],
          ["Pulsadores NA en Paralelo", "S_Local, S_Garita", "Entradas independientes de mando."],
          ["Válvula Selectora / Relé", "OR / K1", "Lógica disyuntiva neumática o eléctrica."]],
         "La ecuación Y = S_Local + S_Garita permite que cualquiera de los pulsadores active de forma autónoma la apertura sin interferir con la otra estación."),
        
        ("Reto 3: El Sistema de Alarma con Memoria (Enclavamiento)",
         "Alarma que captura un pulso transitorio y lo mantiene retenido hasta accionar un botón de paro.",
         "reto3.png",
         "Circuito con lazo de autorretención y memoria electromagnética (reto3.ct).",
         [["Pulsador Start (NA)", "S_Start", "Disparo transitorio de alarma."],
          ["Pulsador Stop (NC)", "S_Stop", "Interrupción prioritaria de corte."],
          ["Relé de Enclavamiento", "K1", "Memoria eléctrica con auto-retención."],
          ["Contacto K1 (NA)", "K1_ret", "Realimentación en paralelo sobre Start."]],
         "La ecuación K1 = (S_Start + K1_ret) · negado(S_Stop) garantiza auto-retención con prioridad de paro."),
        
        ("Reto 4: Ciclo Semiautomático de Taladrado (Final de Carrera)",
         "Husillo que avanza por pulsador manual y retorna automáticamente al tocar la cota máxima.",
         "reto4.png",
         "Circuito semiautomático con inversión mediante final de carrera magnético (reto4.ct).",
         [["Cilindro Doble Efecto", "1A (Husillo)", "Avance lineal de perforación."],
          ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribuidora de avance y retroceso."],
          ["Sensor de Fin de Carrera", "a1 (100%)", "Transductor magnético de retorno autónomo."],
          ["Pulsador Start", "S_Start", "Iniciador del ciclo de trabajo."]],
         "Start conmuta Y1 para avanzar; al tocar a1 a 100 mm, se dispara Y2 invirtiendo la marcha hacia el reposo."),
        
        ("Reto 5: El Movimiento Perpetuo (Ciclo Continuo / Oscilador)",
         "Pistón que oscila indefinidamente entre a0 y a1 al cerrar un interruptor selector de marcha.",
         "reto5.png",
         "Circuito oscilador cíclico continuo con sensores a0 y a1 (reto5.ct).",
         [["Cilindro Doble Efecto", "1A (Oscilador)", "Actuador recíproco continuo."],
          ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Conmutación alternada rápida."],
          ["Sensores Magnéticos", "a0, a1", "Marcas límites de vaivén."],
          ["Interruptor Selector", "S_Auto", "Habilitador del lazo cerrado."]],
         "El lazo cerrado a0 -> Y1 (avance) y a1 -> Y2 (retroceso) produce ondas triangulares ininterrumpidas."),
        
        ("Reto 6: Retardo en la Expulsión de Cajas (Temporizador TON)",
         "Cilindro eyector que debe esperar exactamente 3 segundos tras detectar una caja antes de empujarla.",
         "reto6.png",
         "Circuito temporizado a la conexión On-Delay de 3 segundos (reto6.ct).",
         [["Cilindro Doble Efecto", "1A (Eyector)", "Desvío transversal de bultos."],
          ["Válvula 5/2 Monoestable", "V1 (Y1)", "Distribuidora de expulsión."],
          ["Sensor de Presencia", "S_Caja", "Detección del paquete sobre rodillos."],
          ["Relé Temporizador TON", "K1 (3 s)", "Retardo a la conexión calibrado a 3 segundos."]],
         "La bobina de K1 inicia la cuenta; cumplidos los 3 segundos, su contacto se cierra activando Y1 para expulsar la caja."),
        
        ("Retos 7 y 8: Parada de Emergencia Absoluta y Velocidad Diferencial",
         "Corte general inmediato con retorno por resorte ante E-Stop, combinado con avance lento y retorno acelerado.",
         "reto7_y_8.png",
         "Circuito de parada de emergencia y regulación cinemática asimétrica (reto7_y_8.ct).",
         [["Cilindro Doble Efecto", "1A (Prensa)", "Actuador con cinemática asimétrica."],
          ["Válvula 5/2 Monoestable", "V1 (Y1)", "Posición de reposo por resorte mecánico."],
          ["Estranguladora Antirretorno", "R1", "Regulación al escape delantero al 10%."],
          ["Válvula de Escape Rápido", "V_Esc", "Desahogo libre en retroceso."],
          ["Pulsador Seta (NC)", "E-Stop", "Corte absoluto en cabecera de 24 V."]],
         "El avance se frena por contrapresión al 10%; el retorno es instantáneo por escape rápido. Al pulsar E-Stop, se corta 24 V y el resorte repliega el cilindro de inmediato."),
        
        ("Reto 9: Estación de Clasificación por Presión (Presostato)",
         "El cilindro B solo avanza cuando el cilindro A alcanza 5 bar de fuerza de sujeción real sobre la pieza.",
         "reto9.png",
         "Circuito secuencial condicionado por presostato diferencial (reto9.ct).",
         [["Cilindro A (Sujeción)", "1A", "Mordaza de inmovilización de piezas."],
          ["Cilindro B (Estampado)", "2A", "Actuador secundario subordinado."],
          ["Presostato Neumático", "SP1 (5 bar)", "Transductor de presión a contacto a 24 V."],
          ["Válvulas 5/2 Biestables", "V1, V2", "Distribuidoras independientes."]],
         "Al bloquearse 1A contra la pieza, la presión sube a 5 bar; SP1 conmuta su contacto alimentando Y3 para el avance de 2A."),
        
        ("Reto 10: El Contador de Lotes de Producción",
         "El cilindro dosificador ejecuta exactamente 5 ciclos continuos, tras lo cual se detiene e ilumina un piloto de aviso.",
         "reto10.png",
         "Circuito de control de lote con contador electromecánico de impulsos (reto10.ct).",
         [["Cilindro Doble Efecto", "1A (Dosificador)", "Actuador de inserciones unitarias."],
          ["Contador de Impulsos", "C1 (Preset = 5)", "Bloque decreciente comandado por a0."],
          ["Luz Piloto", "L_Fin", "Testigo visual de lote concluido."],
          ["Pulsador de Reset", "S_Reset", "Restablecimiento de cuenta a 5."]],
         "Cada impacto en a0 decrementa C1. Al llegar a 0, su contacto NC interrumpe la marcha y su contacto NA enciende L_Fin.")
    ]

    for title, desc, img_name, cap_txt, tbl_rows, oper_txt in g1_retos:
        add_heading_3(title)
        add_p(desc, bold_prefix="Problemática: ")
        add_table_data(["Componente", "Designación", "Función en el Sistema"], tbl_rows)
        add_p(oper_txt, bold_prefix="Operación y Lógica: ")
        add_image_or_placeholder(os.path.join(cap_dir, "Guia1", img_name), title, cap_txt)
        add_state_graph_placeholder(f"Gráfica de Estado {title.split(':')[0]}", "Pegar aquí la gráfica de simulación temporal de estado obtenida en FluidSIM.")

    # -------------------------------------------------------------
    # GUIA 2
    # -------------------------------------------------------------
    add_heading_1("2. GUÍA 2: SENSORES Y TEMPORIZADORES EN AUTOMATIZACIÓN INDUSTRIAL")
    add_p("La segunda guía aborda el sensado de proximidad inductivo, capacitivo y óptico, y el control temporal estricto.", bold_prefix="Marco Conceptual: ")

    add_heading_2("2.1. Síntesis de los Ejercicios Guiados 1 al 5 y Circuito de Detención")
    add_p("Se estudiaron la regla de marcas con a0 y a1 (Ejercicio 1), el ciclo semiautomático por posición (Ejercicio 2), la inclusión de relé TON de 3 s (Ejercicio 3), el ciclo continuo de 3 carreras con contador (Ejercicio 4), la secuencia A+ B+ B- A- sin solape de señales (Ejercicio 5) y la estrategia de corte seguro en detencion.ct.", bold_prefix="Fundamentos Guiados: ")
    add_image_or_placeholder(os.path.join(cap_dir, "Guia2", "ejercicio1.png"), "Ejercicio Guiado 1 (Guía 2)", "Regla de marcas virtuales con sensores a0 y a1 (ejercicio1.ct).")
    add_image_or_placeholder(os.path.join(cap_dir, "Guia2", "detencion.png"), "Circuito de Detención Segura", "Esquema de detención y parada controlada de seguridad (detencion.ct).")

    add_heading_2("2.2. Batería de Retos Gamificados en Automatización Industrial")

    g2_retos_data = [
        ("Reto 1: Estación de Prensado con Retardo de Consolidación (TON 4 s)", "Prensa que sostiene 4 segundos de presión en a1 antes de retornar.", "reto1.png", "Prensa con retardo a la conexión de 4 segundos (reto1.ct)."),
        ("Reto 2: Clasificador de Cajas Altas (Sensor Inductivo vs Óptico)", "Eyectar solo cajas metálicas usando sensor inductivo B2 en serie con barrera óptica B1.", "reto2.png", "Discriminación selectiva de piezas metálicas (reto2.ct)."),
        ("Reto 3: Puerta de Hornos Automatizada con Tiempo de Ventilación", "Apertura superior a1 activa extractor y temporizador TON de 5 s antes de cerrar.", "reto3.png", "Apertura, 5 s de purga y cierre automático (reto3.ct)."),
        ("Reto 4: Taladrado con Rompevirutas (Movimiento Cíclico Temporizado)", "Parada intermedia de 1 s en marca am al 50% para quebrar viruta antes de cota final.", "reto4.png", "Taladrado con parada intermedia para desahogo de viruta (reto4.ct)."),
        ("Reto 5: Estación de Llenado y Descarga por Lotes (Contador 5 Eventos)", "Compuerta que realiza 5 descargas rápidas y se bloquea encendiendo piloto verde.", "reto5.png", "Dosificación rápida de 5 descargas con contador (reto5.ct)."),
        ("Reto 6: Doble Barrera de Seguridad Fotoeléctrica (Guillotina)", "Descenso supeditado a dos barreras ópticas NC en serie; invasión repliega por resorte.", "reto6.png", "Guillotina de corte con cortinas ópticas redundantes (reto6.ct)."),
        ("Reto 7: Transferencia Sincronizada de Dos Cilindros (A+ B+ B- A-)", "Secuencia coordinada sin solape de señales con relés auxiliares de fase K1 a K4.", "reto7.png", "Secuencia bi-cilíndrica A+ B+ B- A- sin solape (reto7.ct)."),
        ("Reto 8: Sistema de Alarma por Atasco de Cilindro (Watchdog 3 s)", "Temporizador de 3 s que compite con el avance; si no toca a1, activa relé de falla y luz roja.", "reto8.png", "Temporizador Watchdog de supervisión temporal de atasco (reto8.ct)."),
        ("Reto 9: Enfriamiento Temporizado de Piezas Estampadas", "Al retornar a reposo a0, activa tobera de soplado durante 6 s con temporizador TON.", "reto9.png", "Enfriamiento neumático de 6 segundos tras el conformado (reto9.ct)."),
        ("Reto 10: Control de Flujo con Pausa por Sensor Capacitivo", "Detección de plástico mediante sensor capacitivo induce pausa de 2 s antes de avanzar.", "reto10.png", "Pausa condicional de 2 s ante piezas de polímero (reto10.ct).")
    ]

    for title, desc, img_name, cap_txt in g2_retos_data:
        add_heading_3(title)
        add_p(desc, bold_prefix="Descripción del Caso: ")
        add_image_or_placeholder(os.path.join(cap_dir, "Guia2", img_name), title, cap_txt)
        add_state_graph_placeholder(f"Gráfica de Estado {title.split(':')[0]} (Guía 2)", "Pegar aquí la gráfica de simulación temporal de estado obtenida en FluidSIM.")

    # -------------------------------------------------------------
    # GUIA 3: DESARROLLO PRÁCTICO
    # -------------------------------------------------------------
    add_heading_1("3. GUÍA 3: DESARROLLO PRÁCTICO (SIMULACIÓN DE SISTEMAS NEUMÁTICOS, HIDRÁULICOS Y ELECTRONEUMÁTICOS)")
    add_p(
        "La tercera guía práctica de desarrollo industrial reúne quince (15) casos de estudio orientados a la ingeniería de sistemas ciberfísicos, computación concurrente y control de eventos discretos.",
        bold_prefix="Alcance y Objetivos de la Guía 3: "
    )

    add_heading_2("3.1. Parte 1: Sistemas Neumáticos (Lógica de Fluidos y Control Local)")

    g3_p1 = [
        ("Ejercicio 1: Línea de Empaque de Alimentos (Mando Directo vs Mando Indirecto)",
         "Cilindro de simple efecto para empujar cajas de leche con separación de capas.",
         "ejercicio1.png",
         "Circuito neumático comparativo de mando directo e indirecto (ejercicio1.ct).",
         [["Cilindro Simple Efecto", "1A", "Empuje de cajas de leche."],
          ["Válvula 3/2 Manual", "V_Dir", "Mando directo de potencia."],
          ["Válvula 3/2 Pilotada", "V_Pot", "Válvula de gran sección gobernada por aire."],
          ["Pulsador Auxiliar", "V_Piloto", "Emisor de señal lógica de baja energía."]],
         "En mando directo, el incremento de distancia física provoca retardo de señal (latencia > 350 ms) y caída de presión por fricción viscosa. En mando indirecto, la tubería remota solo transporta una masa mínima para pilotar la válvula principal, reduciendo la latencia a menos de 40 ms y conservando 6 bar íntegros. Justifica la separación de capas entre Interfaz de Usuario y Capa de Potencia."),

        ("Ejercicio 2: Dispositivo de Estampado de Láminas (Compuerta Lógica AND de Seguridad)",
         "Prensa de estampado con mando bimanual estricto para protección contra atrapamientos.",
         "ejercicio2.png",
         "Circuito con válvula de simultaneidad física AND (ejercicio2.ct).",
         [["Cilindro Doble Efecto", "1A (Estampador)", "Prensa de marcado de logotipos."],
          ["Válvula Simultaneidad", "V_AND", "Compuerta fluídica física AND."],
          ["Válvula 5/2 Biestable", "V1", "Distribuidora pilotada por aire."],
          ["Pulsadores Manuales", "S1, S2", "Entradas bimanuales independientes."]],
         "Si una entrada queda trabada en '1' por fraude o bloqueo mecánico, la compuerta física se degrada a mando monomanual peligroso. Para mitigar fallos en sistemas críticos, la norma EN 574 Tipo III C exige módulos bimanuales con detección de sincronismo en ventana menor a 500 ms."),

        ("Ejercicio 3: Tolva de Descarga de Grava (Compuerta Lógica OR / Control Multipunto)",
         "Compuerta de tolva pesada operable desde cabina de control (Punto A) o suelo (Punto B).",
         "ejercicio3.png",
         "Circuito de control multipunto con válvula selectora lanzadera OR (ejercicio3.ct).",
         [["Cilindro Doble Efecto", "1A (Tolva)", "Mecanismo de apertura de compuerta."],
          ["Válvula Selectora", "V_OR", "Lanzadera OR de doble asiento."],
          ["Válvula 5/2 Monoestable", "V1", "Distribuidora de pilotaje de potencia."],
          ["Pulsadores Remotos", "Punto_A, Punto_B", "Estaciones en cabina y suelo."]],
         "Al pulsar desde A, la bola sella el conducto B y canaliza el 100% del aire al pilotaje. Una unión en 'T' fugaría todo el aire por el escape de la válvula inactiva de B, despresurizando el nodo y bloqueando el sistema. La compuerta OR garantiza aislamiento de impedancia y conservación de presión."),

        ("Ejercicio 4: Remachadora de Chasis (Optimización Dinámica y Finales de Carrera)",
         "Remachadora neumática con avance lento regulado y retroceso acelerado por escape rápido.",
         "ejercicio4.png",
         "Circuito con regulación al escape y válvula de escape rápido (ejercicio4.ct).",
         [["Cilindro Doble Efecto", "1A (Remachadora)", "Actuador de prensado."],
          ["Válvula 5/2 Monoestable", "V1", "Distribuidora neumática principal."],
          ["Reguladora Antirretorno", "R_Escape", "Estrangulación al escape delantero."],
          ["Válvula Escape Rápido", "V_ER", "Descarga inmediata a la atmósfera."],
          ["Final de Carrera 3/2", "a1", "Sensor de fin de remachado."]],
         "Regular al escape confiere rigidez neumática al émbolo porque avanza entre dos colchones de presión dosificando el desahogo, evitando el 'stick-slip' que causaría regular a la entrada. La válvula de escape rápido en la cámara trasera eleva la aceleración de retorno al máximo."),

        ("Ejercicio 5: Clasificador de Cajas (Secuencia Concurrente A+ B+ A- B-)",
         "Sistema transferizador bi-cilíndrico que ejecuta A+ B+ A- B- con resolución de deadlocks.",
         "ejercicio5_el_segundo_peor_ejercicio.png",
         "Circuito secuencial estructurado mediante método cascada (ejercicio5_el_segundo_peor_ejercicio.ct).",
         [["Cilindro A (Elevador)", "1A", "Actuador vertical."],
          ["Cilindro B (Empujador)", "2A", "Actuador horizontal."],
          ["Válvulas 5/2 Biestables", "V1, V2", "Distribuidoras de potencia."],
          ["Válvulas 3/2 Rodillo", "a0, a1, b0, b1", "Sensores de realimentación."],
          ["Válvula Inversora", "V_Grupo", "Válvula 5/2 de segmentación de grupos."]],
         "El solapamiento ocurre al finalizar B+, cuando b1 intenta accionar A- mientras la línea de avance aún retiene presión, bloqueando la corredera. La solución por cascada segmenta en Grupo I (A+ B+) y Grupo II (A- B-); la válvula V_Grupo corta la presión de I antes de alimentar II, eliminando señales antagónicas.")
    ]

    for title, desc, img_name, cap_txt, tbl_rows, anal_txt in g3_p1:
        add_heading_3(title)
        add_p(desc, bold_prefix="Caso Real: ")
        add_table_data(["Componente", "Designación", "Función en el Sistema"], tbl_rows)
        add_p(anal_txt, bold_prefix="Análisis del Estudiante: ")
        add_image_or_placeholder(os.path.join(cap_dir, "Guia3", img_name), title, cap_txt)
        add_state_graph_placeholder(f"Gráfica de Estado {title.split(':')[0]} (Guía 3)", "Pegar aquí la gráfica de simulación temporal de estado obtenida en FluidSIM.")

    add_heading_2("3.2. Parte 2: Sistemas Hidráulicos (Alta Presión y Control de Potencia)")

    g3_p2 = [
        ("Ejercicio 6: Prensa Hidráulica de Reciclaje (Manejo de Excepciones por Presión)",
         "Prensa de compactación de plástico PET de alta fuerza ante choque incompresible.",
         None,
         "Esquema hidráulico con grupo motobomba y válvula limitadora de presión de seguridad.",
         [["Grupo Motobomba", "Bomba", "Suministro constante a 150 bar."],
          ["Válvula de Alivio", "V_Alivio", "Seguridad tarada a 180 bar para desvío a tanque."],
          ["Válvula 4/3 Centro Cerrado", "V1", "Control direccional y parada intermedia."],
          ["Cilindro Hidráulico", "1A (Prensa)", "Actuador de compactación de gran tonelaje."]],
         "Al bloquearse el vástago, el caudal cinemático cae a cero y la presión escala a 180 bar abriendo la válvula de alivio. Para Q = 30 L/min (0,0005 m³/s) y delta_p = 180 bar (18 · 10⁶ Pa), la potencia calorífica disipada equivale a P = Q · delta_p = 9000 W = 9,0 kW. Actúa como un manejador de excepciones 'try-catch' físico."),

        ("Ejercicio 7: Elevador de Vehículos de Taller (Lógica de Bloqueo Tolerante a Fallos)",
         "Elevador automotriz vertical que debe congelar la carga ante rotura de manguera o corte eléctrico.",
         None,
         "Esquema hidráulico con válvula antirretorno pilotada en la base del cilindro elevador.",
         [["Cilindro Hidráulico", "1A (Elevador)", "Actuador con carga suspendida de 2 toneladas."],
          ["Antirretorno Pilotado", "V_CheckPilot", "Bloqueo estanco sin fugas de asiento cónico."],
          ["Válvula 4/3 Tandem", "V1", "Distribuidora con descarga de bomba en reposo."],
          ["Línea de Pilotaje", "Línea X", "Señal que desbloquea la retención solo al ordenar bajada."]],
         "Ante apagado de la bomba, el peso del vehículo presiona el aceite contra la válvula antirretorno, cerrándola herméticamente. Funciona como una validación condicional estricta: solo se permite el descenso cuando la válvula de control envía presión explícita por la línea piloto X."),

        ("Ejercicio 8: Dobladora de Tubos (Sistemas de Control de Velocidad Constante)",
         "Curvadora de tubos donde el mandril debe mantener velocidad constante ante cambios de dureza.",
         None,
         "Esquema con válvula reguladora de caudal de 2 vías con compensación de presión.",
         [["Cilindro Hidráulico", "1A (Dobladora)", "Actuador de curvado."],
          ["Estrangulador Simple", "R_Simple", "Orificio variable sensible a delta_p."],
          ["Reguladora 2 Vías Compensada", "V_Compensada", "Regulador con balancín hidrostático."],
          ["Carga Mecánica Variable", "F_Carga", "Incremento de resistencia a mitad de carrera."]],
         "En un orificio simple el caudal depende de sqrt(delta_p), provocando deceleración brusca al endurecerse el material. La válvula reguladora compensada ajusta su apertura mediante un balancín hidrostático interno para conservar delta_p constante, logrando una velocidad perfectamente lineal."),

        ("Ejercicio 9: Prensa de Forja Automática (Optimización vía Circuito Regenerativo)",
         "Prensa pesada con aproximación rápida en vacío y conmutación a fuerza máxima sin agrandar la bomba.",
         None,
         "Esquema hidráulico con conexión regenerativa diferencial.",
         [["Cilindro Diferencial", "1A (Prensa)", "Relación de áreas émbolo/vástago 2:1."],
          ["Válvula Regenerativa", "V_Regen", "Conexión de cámara vástago hacia cámara émbolo."],
          ["Válvula Antirretorno", "V_Descarga", "Descarga a tanque para modo de fuerza máxima."],
          ["Sensor de Impacto", "SP_Forja", "Conmutador entre modo rápido y prensado."]],
         "En modo regenerativo, el caudal expulsado de la cámara delantera se suma al de la bomba (Q_total = Q_bomba + Q_retorno), duplicando la velocidad de avance v = Q_bomba / A_vástago. Al contactar la pieza, la cámara delantera se deriva al tanque aplicando la fuerza total F = p · A_émbolo."),

        ("Ejercicio 10: Brazo de Excavadora (Control Secuencial por Umbrales de Presión)",
         "Brazo desciende libremente; al tocar el suelo y subir la presión, el flujo pasa a la cuchara.",
         None,
         "Esquema con válvula de secuencia comandando dos actuadores acoplados.",
         [["Cilindro 1 (Brazo)", "1A", "Primer actuador en descender."],
          ["Cilindro 2 (Cuchara)", "2A", "Segundo actuador supeditado a umbral."],
          ["Válvula de Secuencia", "V_Sec", "Válvula normalmente cerrada tarada a 80 bar."],
          ["Válvula 4/3 Central", "V1", "Distribuidora de la maniobra completa."]],
         "En el aire la presión es baja (25 bar), insuficiente para abrir la válvula de secuencia tarada a 80 bar. Al tocar tierra, la presión sube bruscamente, vence el resorte de la secuencia y deriva el aceite hacia la cuchara 2A. Si se calibra mal, la cuchara se movería en el aire o nunca excavaría.")
    ]

    for title, desc, img_name, cap_txt, tbl_rows, anal_txt in g3_p2:
        add_heading_3(title)
        add_p(desc, bold_prefix="Caso Real: ")
        add_table_data(["Componente", "Designación", "Función en el Sistema"], tbl_rows)
        add_p(anal_txt, bold_prefix="Análisis del Estudiante: ")
        add_image_or_placeholder(None, title, cap_txt)
        add_state_graph_placeholder(f"Gráfica de Estado {title.split(':')[0]} (Guía 3)", "Pegar aquí la gráfica de simulación temporal de estado obtenida en FluidSIM.")

    add_heading_2("3.3. Parte 3: Sistemas Electroneumáticos (Lógica Cableada e Interfaces Digitales)")

    g3_p3 = [
        ("Ejercicio 11: Dosificador de Embotelladora (Mando Indirecto y Aislamiento Eléctrico)",
         "Tapado de botellas mediante sensor óptico y relé intermedio de aislamiento galvánico.",
         "ejercicio11.png",
         "Circuito de mando indirecto con relé de aislamiento galvánico (ejercicio11.ct).",
         [["Cilindro Simple Efecto", "1A (Tapador)", "Inserción de tapas plásticas."],
          ["Electroválvula 3/2 Monoestable", "V1 (Y1)", "Válvula solenoide de potencia."],
          ["Sensor Óptico", "B1", "Transductor de baja corriente a 24 V."],
          ["Relevador de Aislamiento", "K1", "Relé intermedio para desacoplamiento galvánico."]],
         "Conmutar directamente un solenoide inductivo induciría sobretensiones por fem = -L · di/dt que destruirían los transistores del sensor. El relé K1 actúa como middleware de hardware: el lazo de control opera en miliamperios y sus contactos manejan la corriente inductiva de potencia."),

        ("Ejercicio 12: Estación de Estampado (Autorretención con Prioridad al Paro)",
         "Marcado de códigos con avance por pulso de marcha y parada con prioridad absoluta.",
         "ejercicio12.png",
         "Circuito con lazo de autorretención y prioridad de paro (ejercicio12.ct).",
         [["Cilindro Doble Efecto", "1A (Marcador)", "Pistón de codificación."],
          ["Electroválvula 5/2 Monoestable", "V1 (Y1)", "Distribuidora con retorno por muelle."],
          ["Pulsador Start (NA)", "S1", "Disparo transitorio de marcha."],
          ["Pulsador Stop (NC)", "S0", "Botón de interrupción prioritario."],
          ["Relé de Autorretención", "K1", "Memoria biestable con contacto auxiliar."]],
         "La ecuación K1 = (S1 + K1_ret) · negado(S0) demuestra que oprimir simultáneamente S1 y S0 anula la corriente hacia K1 porque S0 abre mecánicamente toda la rama en cabecera. El sistema cae de forma determinista en un '0' lógico seguro, estándar inviolable en sistemas críticos."),

        ("Ejercicio 13: Taladro de Banco Industrial (Sensores Reed Switches)",
         "Taladro que solo avanza con pieza validada y cilindro en reposo, invirtiendo en cota final.",
         "ejercicio13.png",
         "Circuito con sensores reed switches de estado sólido A0 y A1 (ejercicio13.ct).",
         [["Cilindro Doble Efecto", "1A (Taladro)", "Actuador de penetración axial."],
          ["Electroválvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribuidora pilotada por solenoide."],
          ["Reed Switch Reposo", "A0 (0%)", "Confirmación magnética de posición superior."],
          ["Reed Switch Fondo", "A1 (100%)", "Confirmación de cota máxima de desbaste."],
          ["Detector de Pieza", "S_Pieza", "Interruptor de validación de carga de material."]],
         "Los sensores reed switches transforman el movimiento continuo en un Sistema de Eventos Discretos (DES). Operan por interrupción asíncrona de hardware: en el instante físico en que el imán cierra el contacto A1, se gatilla el retroceso en tiempo real sin las latencias que causaría un polling por software."),

        ("Ejercicio 14: Horno de Curado de Pintura (Lógica de Temporización On-Delay)",
         "Compuerta que permanece cerrada exactamente 5 segundos de curado antes de abrirse.",
         "ejercicio14.png",
         "Circuito con temporizador On-Delay de 5 segundos (ejercicio14.ct).",
         [["Cilindro Doble Efecto", "1A (Compuerta)", "Actuador de cierre y apertura."],
          ["Electroválvula 5/2 Monoestable", "V1 (Y1)", "Distribuidora con retorno por resorte."],
          ["Sensor de Cierre", "A1 (100%)", "Sensor que confirma hermeticidad."],
          ["Relé Temporizador On-Delay", "K_Curado (5 s)", "Temporizador a la conexión."],
          ["Contacto Temporizado NC", "K_Curado_nc", "Contacto que desenergiza Y1 al expirar."]],
         "El paso del tiempo se modela como una transición continua en un estado latente. Si A1 sufre rebote mecánico (bouncing) por vibración de impacto, el reloj se reiniciaría continuamente. El circuito industrial debe integrar lazos de autorretención o filtros antirrebote de hardware para estabilizar la señal."),

        ("Ejercicio 15: Marcadora de Piezas por Lote (Lógica de Conteo y Bucles Finitos)",
         "Grabadora en vaivén continuo que debe detenerse al completar 4 piezas con luz de aviso.",
         "ejercicio15.png",
         "Circuito de control de lote con contador electromecánico preconfigurado a 4 (ejercicio15.ct).",
         [["Cilindro Doble Efecto", "1A (Marcadora)", "Actuador de grabado por impacto."],
          ["Electroválvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribuidora de vaivén rápido."],
          ["Sensores de Posición", "A0, A1", "Marcas magnéticas para ciclo oscilante."],
          ["Contador Eléctrico", "C1 (Preset = 4)", "Contador decreciente de impulsos."],
          ["Luz de Alerta", "L_Lote", "Indicador óptico de lote finalizado."],
          ["Pulsador de Reset", "S_Reset", "Restablecimiento de memoria a 4."]],
         "El contador C1 es la materialización en hardware cableado de un bucle 'for i = 0 to 3'. Cada pulso de A0 decrementa el acumulador; al llegar a cero, se abre el contacto que alimenta la marcha y se activa L_Lote. El sistema permanece enclavado hasta que el operario pulsa S_Reset para recargar el valor 4.")
    ]

    for title, desc, img_name, cap_txt, tbl_rows, anal_txt in g3_p3:
        add_heading_3(title)
        add_p(desc, bold_prefix="Caso Real: ")
        add_table_data(["Componente", "Designación", "Función en el Sistema"], tbl_rows)
        add_p(anal_txt, bold_prefix="Análisis del Estudiante: ")
        add_image_or_placeholder(os.path.join(cap_dir, "Guia3", img_name), title, cap_txt)
        add_state_graph_placeholder(f"Gráfica de Estado {title.split(':')[0]} (Guía 3)", "Pegar aquí la gráfica de simulación temporal de estado obtenida en FluidSIM.")

    # -------------------------------------------------------------
    # CONCLUSIONES MAESTRAS
    # -------------------------------------------------------------
    add_heading_1("4. CONCLUSIONES GENERALES Y BUENAS PRÁCTICAS EN AUTOMATIZACIÓN DE PROCESOS")
    add_p(
        "El desarrollo integral de los 35 casos y retos de estudio contenidos en las tres guías de laboratorio consolida la formación del Ingeniero de Sistemas en el modelado y simulación de sistemas ciberfísicos e industriales. Se constató que las decisiones de diseño a nivel de control lógico impactan de manera directa la estabilidad, la cinemática y la eficiencia energética de las plantas de potencia. La segmentación estructurada de estados mediante cascada erradica problemas de concurrencia y deadlocks en secuencias complejas. El uso de transductores especializados permite construir lazos de control adaptativo gobernados por eventos físicos reales, mientras que los protocolos de fallo seguro, compuertas bimanuales certificadas, válvulas antirretorno pilotadas y temporizadores de supervisión watchdog garantizan el cumplimiento de los estándares internacionales de seguridad operativa y confiabilidad funcional.",
        bold_prefix="Síntesis de Ingeniería: "
    )

    targets = [
        r"C:\Users\jr10p\Downloads\Informe_Laboratorio_Automatizacion_FluidSIM_Guias_1_2_y_3_REVISADO.docx",
        r"C:\Users\jr10p\Downloads\Informe_Laboratorio_Automatizacion_FluidSIM_Guias_1_2_y_3_CON_IMAGENES.docx",
        r"C:\Users\jr10p\Downloads\Informe_Laboratorio_Automatizacion_FluidSIM_Guias_1_2_y_3.docx",
        r"C:\Users\jr10p\source\repos\SIFTC\Informe_Laboratorio_Automatizacion_FluidSIM_Guias_1_2_y_3.docx"
    ]
    for t in targets:
        try:
            doc.save(t)
            print("Master docx with embedded images saved successfully to:", t)
        except Exception as e:
            print("Could not save to", t, ":", e)

if __name__ == "__main__":
    generate_master_with_images()
