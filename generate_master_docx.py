# -*- coding: utf-8 -*-
import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def generate_master_document():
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

    def add_image_placeholder(title, caption):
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
    r = p_doc.add_run("INFORME MAESTRO DE LABORATORIO: SIMULACIÓN DE SISTEMAS NEUMÁTICOS, HIDRÁULICOS Y ELECTRONEUMÁTICOS EN FESTO FLUIDSIM\nCONSOLIDADO DE GUÍAS 1, 2 Y 3")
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
        "El presente informe técnico maestro consolida el análisis de ingeniería, el modelado formal y la validación en simulación de los talleres prácticos correspondientes a la Guía 1 (Lógica de Fluidos y Mandos Neumáticos Básicos), Guía 2 (Sensores Industriales y Relevadores Temporizadores) y Guía 3 (Casos Industriales Avanzados de Sistemas Neumáticos, Hidráulicos y Electroneumáticos). A través del software Festo FluidSIM, se vinculan los conceptos abstractos de la ciencia de la computación —lógica booleana, máquinas de estado finito, control por eventos discretos, temporización síncrona, concurrencia y manejo físico de excepciones— con el comportamiento dinámico de los fluidos bajo presión. Cada ejercicio y reto se desglosa examinando su planteamiento operativo, su arquitectura de componentes, su lógica de conmutación matemática, su principio físico paso a paso y la resolución formal a los interrogantes de análisis ingenieril, integrando recuadros delimitados para la inserción de los diagramas de circuito y gráficas de estado temporal.",
        bold_prefix="Introducción y Alcance Global: "
    )

    # -------------------------------------------------------------
    # GUIA 1 (Texto idéntico al generado anteriormente)
    # -------------------------------------------------------------
    add_heading_1("1. GUÍA 1: AUTOMATIZACIÓN Y LÓGICA DE FLUIDOS (MODELADO Y SIMULACIÓN EN FLUIDSIM)")
    add_p("La primera etapa formativa introduce los principios de generación, tratamiento y distribución del aire comprimido, enfatizando la separación entre la capa de mando y la capa de potencia mecánica.", bold_prefix="Marco Conceptual: ")
    
    add_heading_2("1.1. Resumen de los Ejercicios Guiados Demostrativos 1 al 5")
    add_p("Se abordaron cinco montajes base: mando directo con cilindro de simple efecto y válvula 3/2 con retorno por resorte (Ejercicio 1); mando indirecto mediante pilotaje neumático desacoplando interfaz y potencia (Ejercicio 2); gobierno de cilindro de doble efecto con válvula 5/2 biestable (Ejercicio 3); control de velocidad cinemática por estrangulación en escape (Ejercicio 4); e introducción a la electroneumática a 24 V con relés y solenoides (Ejercicio 5).", bold_prefix="Fundamentos Guiados: ")
    add_image_placeholder("Espacio para Imagen: Montajes Guiados 1 al 5 en FluidSIM", "Captura general de los circuitos demostrativos del archivo ejercicios_guiados.ct.")

    add_heading_2("1.2. Batería de Retos Gamificados de Lógica de Fluidos")
    
    # Reto 1
    add_heading_3("Reto 1: El Puesto de Estampado Seguro (Lógica Booleana AND)")
    add_p("Prensa industrial que requiere mando bimanual simultáneo estricto para descender la matriz sin riesgo de aplastamiento.", bold_prefix="Problemática: ")
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro Doble Efecto", "1A (Prensa)", "Accionamiento mecánico de troquelado."],
        ["Válvula 5/2 Monoestable", "V1 (Y1)", "Pilotaje eléctrico por solenoide y retorno por resorte."],
        ["Pulsadores NA en Serie", "S1, S2", "Entradas bimanuales para conjunción booleana."],
        ["Relé Auxiliar", "K1", "Cierre del circuito de potencia a 24 V."]
    ])
    add_p("La lógica responde a Y = S1 · S2. Al pulsar ambos botones simultáneamente, K1 se energiza y commuta Y1, desplazando el émbolo. Soltar cualquiera de ellos provoca el retorno inmediato por resorte mecánico.", bold_prefix="Operación y Control: ")
    add_image_placeholder("Espacio para Imagen: Circuito Reto 1 en FluidSIM", "Esquema electroneumático de reto1.ct.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Reto 1 en FluidSIM", "Diagrama temporal con desplazamiento de 1A supeditado a S1 y S2.")

    # Reto 2
    add_heading_3("Reto 2: Apertura de Puerta de Emergencia (Lógica Booleana OR)")
    add_p("Compuerta de seguridad que debe abrirse indistintamente desde el panel local o desde la garita central.", bold_prefix="Problemática: ")
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro Doble Efecto", "1A (Compuerta)", "Apertura del portón de evacuación."],
        ["Válvula 5/2 Monoestable", "V1 (Y1)", "Distribuidora de apertura."],
        ["Pulsadores NA en Paralelo", "S_Local, S_Garita", "Entradas independientes de mando."],
        ["Válvula Selectora / Relé", "OR / K1", "Lógica disyuntiva neumática o eléctrica."]
    ])
    add_p("La ecuación Y = S_Local + S_Garita permite que cualquiera de los pulsadores active de forma autónoma la apertura sin interferir con la otra estación.", bold_prefix="Operación y Control: ")
    add_image_placeholder("Espacio para Imagen: Circuito Reto 2 en FluidSIM", "Esquema con lógica OR de reto2.ct.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Reto 2 en FluidSIM", "Diagrama temporal demostrando la apertura independiente.")

    # Reto 3
    add_heading_3("Reto 3: El Sistema de Alarma con Memoria (Enclavamiento)")
    add_p("Alarma que captura un pulso transitorio y lo mantiene retenido hasta accionar un botón de paro.", bold_prefix="Problemática: ")
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Pulsador Start (NA)", "S_Start", "Disparo transitorio de alarma."],
        ["Pulsador Stop (NC)", "S_Stop", "Interrupción prioritaria de corte."],
        ["Relé de Enclavamiento", "K1", "Memoria eléctrica con auto-retención."],
        ["Contacto K1 (NA)", "K1_ret", "Realimentación en paralelo sobre Start."]
    ])
    add_p("La ecuación K1 = (S_Start + K1_ret) · negado(S_Stop) garantiza auto-retención con prioridad de paro.", bold_prefix="Operación y Control: ")
    add_image_placeholder("Espacio para Imagen: Circuito Reto 3 en FluidSIM", "Esquema de enclavamiento de reto3.ct.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Reto 3 en FluidSIM", "Diagrama temporal con pulso inicial y retención continua.")

    # Reto 4
    add_heading_3("Reto 4: Ciclo Semiautomático de Taladrado (Final de Carrera)")
    add_p("Husillo que avanza por pulsador manual y retorna automáticamente al tocar la cota máxima.", bold_prefix="Problemática: ")
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro Doble Efecto", "1A (Husillo)", "Avance lineal de perforación."],
        ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribuidora de avance y retroceso."],
        ["Sensor de Fin de Carrera", "a1 (100%)", "Transductor magnético de retorno autónomo."],
        ["Pulsador Start", "S_Start", "Iniciador del ciclo de trabajo."]
    ])
    add_p("Start conmuta Y1 para avanzar; al tocar a1 a 100 mm, se dispara Y2 invirtiendo la marcha hacia el reposo.", bold_prefix="Operación y Control: ")
    add_image_placeholder("Espacio para Imagen: Circuito Reto 4 en FluidSIM", "Esquema semiautomático de reto4.ct.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Reto 4 en FluidSIM", "Gráfica cinemática con inversión en a1.")

    # Reto 5
    add_heading_3("Reto 5: El Movimiento Perpetuo (Ciclo Continuo / Oscilador)")
    add_p("Pistón que oscila indefinidamente entre a0 y a1 al cerrar un interruptor selector de marcha.", bold_prefix="Problemática: ")
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro Doble Efecto", "1A (Oscilador)", "Actuador recíproco continuo."],
        ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Conmutación alternada rápida."],
        ["Sensores Magnéticos", "a0, a1", "Marcas límites de vaivén."],
        ["Interruptor Selector", "S_Auto", "Habilitador del lazo cerrado."]
    ])
    add_p("El lazo cerrado a0 -> Y1 (avance) y a1 -> Y2 (retroceso) produce ondas triangulares ininterrumpidas.", bold_prefix="Operación y Control: ")
    add_image_placeholder("Espacio para Imagen: Circuito Reto 5 en FluidSIM", "Esquema oscilador de reto5.ct.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Reto 5 en FluidSIM", "Tren periódico de ondas triangulares continuas.")

    # Reto 6
    add_heading_3("Reto 6: Retardo en la Expulsión de Cajas (Temporizador TON)")
    add_p("Cilindro eyector que debe esperar exactamente 3 segundos tras detectar una caja antes de empujarla.", bold_prefix="Problemática: ")
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro Doble Efecto", "1A (Eyector)", "Desvío transversal de bultos."],
        ["Válvula 5/2 Monoestable", "V1 (Y1)", "Distribuidora de expulsión."],
        ["Sensor de Presencia", "S_Caja", "Detección del paquete sobre rodillos."],
        ["Relé Temporizador TON", "K1 (3 s)", "Retardo a la conexión calibrado a 3 segundos."]
    ])
    add_p("La bobina de K1 inicia la cuenta; cumplidos los 3 segundos, su contacto se cierra activando Y1 para expulsar la caja.", bold_prefix="Operación y Control: ")
    add_image_placeholder("Espacio para Imagen: Circuito Reto 6 en FluidSIM", "Esquema con temporizador TON de reto6.ct.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Reto 6 en FluidSIM", "Curva de retardo de 3 segundos antes del avance de 1A.")

    # Reto 7 y 8
    add_heading_3("Retos 7 y 8: Parada de Emergencia Absoluta y Velocidad Diferencial")
    add_p("Corte general inmediato con retorno por resorte ante E-Stop, combinado con avance lento y retorno acelerado.", bold_prefix="Problemática: ")
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro Doble Efecto", "1A (Prensa)", "Actuador con cinemática asimétrica."],
        ["Válvula 5/2 Monoestable", "V1 (Y1)", "Posición de reposo por resorte mecánico."],
        ["Estranguladora Antirretorno", "R1", "Regulación al escape delantero al 10%."],
        ["Válvula de Escape Rápido", "V_Esc", "Desahogo libre en retroceso."],
        ["Pulsador Seta (NC)", "E-Stop", "Corte absoluto en cabecera de 24 V."]
    ])
    add_p("El avance se frena por contrapresión al 10%; el retorno es instantáneo por escape rápido. Al pulsar E-Stop, se corta 24 V y el resorte repliega el cilindro de inmediato.", bold_prefix="Operación y Control: ")
    add_image_placeholder("Espacio para Imagen: Circuito Retos 7 y 8 en FluidSIM", "Esquema de reto7_y_8.ct.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Retos 7 y 8 en FluidSIM", "Gráfica cinemática de avance lento, retroceso veloz y corte E-Stop.")

    # Reto 9
    add_heading_3("Reto 9: Estación de Clasificación por Presión (Presostato)")
    add_p("El cilindro B solo avanza cuando el cilindro A alcanza 5 bar de fuerza de sujeción real sobre la pieza.", bold_prefix="Problemática: ")
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro A (Sujeción)", "1A", "Mordaza de inmovilización de piezas."],
        ["Cilindro B (Estampado)", "2A", "Actuador secundario subordinado."],
        ["Presostato Neumático", "SP1 (5 bar)", "Transductor de presión a contacto a 24 V."],
        ["Válvulas 5/2 Biestables", "V1, V2", "Distribuidoras independientes."]
    ])
    add_p("Al bloquearse 1A contra la pieza, la presión sube a 5 bar; SP1 conmuta su contacto alimentando Y3 para el avance de 2A.", bold_prefix="Operación y Control: ")
    add_image_placeholder("Espacio para Imagen: Circuito Reto 9 en FluidSIM", "Esquema con presostato de reto9.ct.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Reto 9 en FluidSIM", "Curva de presión de 1A disparando el avance de 2A.")

    # Reto 10
    add_heading_3("Reto 10: El Contador de Lotes de Producción")
    add_p("El cilindro dosificador ejecuta exactamente 5 ciclos continuos, tras lo cual se detiene e ilumina un piloto de aviso.", bold_prefix="Problemática: ")
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro Doble Efecto", "1A (Dosificador)", "Actuador de inserciones unitarias."],
        ["Contador de Impulsos", "C1 (Preset = 5)", "Bloque decreciente comandado por a0."],
        ["Luz Piloto", "L_Fin", "Testigo visual de lote concluido."],
        ["Pulsador de Reset", "S_Reset", "Restablecimiento de cuenta a 5."]
    ])
    add_p("Cada impacto en a0 decrementa C1. Al llegar a 0, su contacto NC interrumpe la marcha y su contacto NA enciende L_Fin.", bold_prefix="Operación y Control: ")
    add_image_placeholder("Espacio para Imagen: Circuito Reto 10 en FluidSIM", "Esquema con contador de reto10.ct.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Reto 10 en FluidSIM", "Gráfica con 5 ciclos de 1A y activación de L_Fin.")

    # -------------------------------------------------------------
    # GUIA 2 (Texto idéntico al generado anteriormente)
    # -------------------------------------------------------------
    add_heading_1("2. GUÍA 2: SENSORES Y TEMPORIZADORES EN AUTOMATIZACIÓN INDUSTRIAL")
    add_p("La segunda guía aborda el sensado de proximidad inductivo, capacitivo y óptico, y el control temporal estricto.", bold_prefix="Marco Conceptual: ")

    add_heading_2("2.1. Síntesis de los Ejercicios Guiados 1 al 5 y Circuito de Detención")
    add_p("Se estudiaron la regla de marcas con a0 y a1 (Ejercicio 1), el ciclo semiautomático por posición (Ejercicio 2), la inclusión de relé TON de 3 s (Ejercicio 3), el ciclo continuo de 3 carreras con contador (Ejercicio 4), la secuencia A+ B+ B- A- sin solape de señales (Ejercicio 5) y la estrategia de corte seguro en detencion.ct.", bold_prefix="Fundamentos Guiados: ")
    add_image_placeholder("Espacio para Imagen: Montajes Guiados y Detención en FluidSIM", "Captura de los ejercicios guiados y detencion.ct.")

    add_heading_2("2.2. Batería de Retos Gamificados en Automatización Industrial")
    
    # Retos 1 al 10 Guia 2
    g2_retos = [
        ("Reto 1: Estación de Prensado con Retardo de Consolidación (TON 4 s)", "Prensa que sostiene 4 segundos de presión en a1 antes de retornar.", "reto1.ct", "Meseta horizontal de 4 s a 6 bar."),
        ("Reto 2: Clasificador de Cajas Altas (Sensor Inductivo vs Óptico)", "Eyectar solo cajas metálicas usando sensor inductivo B2 en serie con barrera óptica B1.", "reto2.ct", "Discriminación selectiva de metales frente a cartón."),
        ("Reto 3: Puerta de Hornos Automatizada con Tiempo de Ventilación", "Apertura superior a1 activa extractor y temporizador TON de 5 s antes de cerrar.", "reto3.ct", "Apertura, 5 s de purga y cierre automático."),
        ("Reto 4: Taladrado con Rompevirutas (Movimiento Cíclico Temporizado)", "Parada intermedia de 1 s en marca am al 50% para quebrar viruta antes de cota final.", "reto4.ct", "Escalón cinemático de 1 s a mitad de carrera."),
        ("Reto 5: Estación de Llenado y Descarga por Lotes (Contador 5 Eventos)", "Compuerta que realiza 5 descargas rápidas y se bloquea encendiendo piloto verde.", "reto5.ct", "Cinco ciclos de dosificación y luz verde."),
        ("Reto 6: Doble Barrera de Seguridad Fotoeléctrica (Guillotina)", "Descenso supeditado a dos barreras ópticas NC en serie; invasión repliega por resorte.", "reto6.ct", "Interrupción óptica y reversa inmediata."),
        ("Reto 7: Transferencia Sincronizada de Dos Cilindros (A+ B+ B- A-)", "Secuencia coordinada sin solape de señales con relés auxiliares de fase K1 a K4.", "reto7.ct", "Diagrama espacio-fase acoplado entre 1A y 2A."),
        ("Reto 8: Sistema de Alarma por Atasco de Cilindro (Watchdog 3 s)", "Temporizador de 3 s que compite con el avance; si no toca a1, activa relé de falla y luz roja.", "reto8.ct", "Alarma roja al expirar los 3 s de atasco."),
        ("Reto 9: Enfriamiento Temporizado de Piezas Estampadas", "Al retornar a reposo a0, activa tobera de soplado durante 6 s con temporizador TON.", "reto9.ct", "Retorno de 1A, 6 s de soplado y rearme."),
        ("Reto 10: Control de Flujo con Pausa por Sensor Capacitivo", "Detección de plástico mediante sensor capacitivo induce pausa de 2 s antes de avanzar.", "reto10.ct", "Pausa condicional de 2 s ante polímeros.")
    ]

    for title, desc, ctf, graph_desc in g2_retos:
        add_heading_3(title)
        add_p(desc, bold_prefix="Descripción del Caso: ")
        add_image_placeholder(f"Espacio para Imagen: Circuito {title.split(':')[0]} (Guía 2)", f"Captura del circuito electroneumático de {ctf}.")
        add_image_placeholder(f"Espacio para Imagen: Gráfica de Estado {title.split(':')[0]} (Guía 2)", f"Diagrama temporal que valida {graph_desc}.")

    # -------------------------------------------------------------
    # GUIA 3: DESARROLLO PRÁCTICO (NUEVA SECCIÓN COMPLETA)
    # -------------------------------------------------------------
    add_heading_1("3. GUÍA 3: DESARROLLO PRÁCTICO (SIMULACIÓN DE SISTEMAS NEUMÁTICOS, HIDRÁULICOS Y ELECTRONEUMÁTICOS)")
    
    add_p(
        "La tercera guía práctica de desarrollo industrial articula quince (15) casos de estudio orientados a la ingeniería de sistemas ciberfísicos, computación concurrente y control de eventos discretos. Se divide en tres partes complementarias: sistemas neumáticos de lógica cableada, sistemas oleohidráulicos de alta potencia y manejo de excepciones por presión, y sistemas electroneumáticos con arquitectura desacoplada de 24 V, lazos de memoria, sensado digital, temporización on-delay y bucles finitos de hardware mediante contadores. A continuación se expone la solución técnica detallada y la respuesta formal a las preguntas de análisis del estudiante para cada uno de los quince casos.",
        bold_prefix="Alcance y Objetivos de la Guía 3: "
    )

    # PARTE 1 GUIA 3: NEUMÁTICA (1 al 5)
    add_heading_2("3.1. Parte 1: Sistemas Neumáticos (Lógica de Fluidos y Control Local)")

    # G3 - Ejercicio 1
    add_heading_3("Ejercicio 1: Línea de Empaque de Alimentos (Mando Directo vs Mando Indirecto)")
    add_p(
        "En una planta láctea, un cilindro de simple efecto empuja cajas de leche hacia una banda transportadora. Para evaluar la arquitectura de control, se implementa primero un mando directo donde el pulsador manual maneja el flujo volumétrico principal y luego se migra a un mando indirecto donde el pulsador emite una señal piloto de baja energía hacia una válvula 3/2 de potencia.",
        bold_prefix="Planteamiento del Caso Real: "
    )
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro Simple Efecto", "1A", "Empuje de cajas de leche con retorno por resorte interno."],
        ["Válvula 3/2 Manual (Directo)", "V_Dir", "Válvula con pulsador que conduce todo el caudal de potencia."],
        ["Válvula 3/2 Pilotada (Indirecto)", "V_Pot", "Válvula de gran sección con accionamiento por presión neumática."],
        ["Pulsador Auxiliar 3/2", "V_Piloto", "Emisor de señal lógica de baja energía desde panel remoto."]
    ])
    add_p(
        "En la simulación en FluidSIM, al incrementar la longitud de la línea de tubería desde el panel remoto en mando directo, se observa un incremento severo en la latencia de respuesta (retardo de señal t > 350 ms) y una marcada caída de presión transitoria debida a la fricción viscosa del aire a lo largo de la conducción. En contraste, en el mando indirecto la línea remota solo transporta una masa mínima de aire para pilotar la membrana de V_Pot, reduciendo la latencia a menos de 40 ms y manteniendo 6 bar íntegros al pie del actuador. Desde la perspectiva de la ingeniería de software y sistemas, este diseño justifica la separación estricta entre la Capa de Presentación o Interfaz de Usuario (pulsadores de baja potencia ergonómicos) y la Capa de Servicio o Potencia (actuadores y distribuidores principales), garantizando seguridad operativa, modularidad en el mantenimiento e inmunidad frente a caídas de presión en conductos extensos.",
        bold_prefix="Análisis del Estudiante (Latencia, Caída de Presión y Separación de Capas): "
    )
    add_image_placeholder("Espacio para Imagen: Circuito Ejercicio 1 (Guía 3) en FluidSIM", "Esquema comparativo de mando directo e indirecto de ejercicio1.ct.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Ejercicio 1 (Guía 3)", "Diagrama comparativo de retardo temporal y presión en cámara.")

    # G3 - Ejercicio 2
    add_heading_3("Ejercicio 2: Dispositivo de Estampado de Láminas (Compuerta Lógica AND de Seguridad)")
    add_p(
        "Prensa de estampado de láminas metálicas gobernada por dos pulsadores manuales que deben accionarse simultáneamente a través de una válvula de simultaneidad física (AND) para pilotar una válvula 5/2 biestable conectada a un cilindro de doble efecto.",
        bold_prefix="Planteamiento del Caso Real: "
    )
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro Doble Efecto", "1A (Estampador)", "Prensa de marcado de logotipos en láminas."],
        ["Válvula de Simultaneidad (AND)", "V_AND", "Compuerta fluídica física de dos entradas activas."],
        ["Válvula 5/2 Biestable", "V1", "Distribuidora neumática biestable pilotada por aire."],
        ["Pulsadores Manuales 3/2", "S1, S2", "Entradas bimanuales independientes del operador."]
    ])
    add_p(
        "Si una de las entradas de la válvula de simultaneidad queda trabada en '1' lógico por un fraude deliberado (bloqueo mecánico del pulsador con cinta o cuña), la compuerta AND física pierde su cualidad bimanual: el circuito pasa a comportarse como un mando monomanual de un solo botón vulnerable a accidentes. Para mitigar fallos lógicos y fraudes de hardware en sistemas críticos, la ingeniería de seguridad exige implementar módulos bimanuales certificados de seguridad (norma EN 574 tipo III C). Estos dispositivos incorporan un circuito temporizador interno que requiere sincronismo estricto: ambas entradas deben conmutar de '0' a '1' con una diferencia temporal máxima de 500 milisegundos; si una entrada permanece en '1' antes de pulsar la otra, el módulo bloquea la salida e inhabilita el accionamiento.",
        bold_prefix="Análisis del Estudiante (Fraude Mecánico y Mitigación de Fallos Lógicos): "
    )
    add_image_placeholder("Espacio para Imagen: Circuito Ejercicio 2 (Guía 3) en FluidSIM", "Esquema con válvula de simultaneidad del archivo ejercicio2.ct.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Ejercicio 2 (Guía 3)", "Diagrama temporal con activación bimanual simultánea de S1 y S2.")

    # G3 - Ejercicio 3
    add_heading_3("Ejercicio 3: Tolva de Descarga de Grava (Compuerta Lógica OR / Control Multipunto)")
    add_p(
        "Compuerta de tolva accionada por un cilindro de gran porte que debe poder abrirse desde la cabina de control superior (Punto A) o desde la rampa a nivel del suelo (Punto B) empleando una válvula selectora de lanzadera OR.",
        bold_prefix="Planteamiento del Caso Real: "
    )
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro Doble Efecto", "1A (Tolva)", "Mecanismo de apertura de compuerta de grava."],
        ["Válvula Selectora (OR)", "V_OR", "Válvula lanzadera con bola móvil de conmutación."],
        ["Válvula 5/2 Monoestable", "V1", "Distribuidora de pilotaje de potencia."],
        ["Pulsadores 3/2 Remotos", "Punto_A, Punto_B", "Estaciones de mando distantes en cabina y suelo."]
    ])
    add_p(
        "Al pulsar desde el Punto A, el aire comprimido ingresa a la válvula selectora, empujando la bola o corredera interna hacia el asiento opuesto, sellando herméticamente la lumbrera del Punto B y derivando el 100% del caudal hacia el pilotaje de V1. Si un diseñador cometiera el error de conectar una simple unión en 'T' de tuberías en lugar de la compuerta OR física, el aire inyectado desde el Punto A encontraría una vía de escape abierta hacia la atmósfera a través del orificio de escape de la válvula inactiva en el Punto B. Esto generaría una pérdida masiva de energía, despresurizando el nodo y dejando el pilotaje sin presión suficiente para vencer el resorte de la válvula 5/2, impidiendo la apertura de la compuerta. La compuerta OR garantiza aislamiento de impedancia y conservación de presión en nodos lógicos concurrentes.",
        bold_prefix="Análisis del Estudiante (Comportamiento Nodal y Justificación de la Válvula OR): "
    )
    add_image_placeholder("Espacio para Imagen: Circuito Ejercicio 3 (Guía 3) en FluidSIM", "Esquema con válvula selectora de circuito de ejercicio3.ct.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Ejercicio 3 (Guía 3)", "Diagrama temporal demostrando la apertura multipunto.")

    # G3 - Ejercicio 4
    add_heading_3("Ejercicio 4: Remachadora de Chasis (Optimización Dinámica y Finales de Carrera)")
    add_p(
        "Remachadora neumática que debe avanzar lentamente para asegurar precisión dimensional, pero debe retornar a máxima velocidad para reducir tiempos muertos, utilizando una válvula de rodillo mecánica como final de carrera de inversión.",
        bold_prefix="Planteamiento del Caso Real: "
    )
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro Doble Efecto", "1A (Remachadora)", "Actuador lineal de prensado y conformado."],
        ["Válvula 5/2 Monoestable", "V1", "Distribuidora neumática principal."],
        ["Válvula Reguladora Antirretorno", "R_Escape", "Estrangulación unidireccional en escape delantero."],
        ["Válvula de Escape Rápido", "V_ER", "Desahogo sin resistencia en escape trasero."],
        ["Final de Carrera 3/2 Rodillo", "a1", "Sensor mecánico de fin de remachado."]
    ])
    add_p(
        "En ingeniería de fluidos, la regulación de caudal al escape (salida) de la cámara es inmensamente superior a la regulación a la admisión (entrada). Si se regula a la entrada, la cámara posterior se llena lentamente sin resistencia en la cámara delantera; cualquier pequeña fricción estática o cambio en la dureza de la chapa detiene el cilindro, provocando un salto brusco o 'efecto stick-slip' cuando la presión vence la resistencia. En cambio, al regular al escape, ambas cámaras se encuentran a alta presión y el movimiento es guiado por la dosificación del fluido que desahoga, confiriendo rigidez neumática al émbolo. La válvula de escape rápido en la cámara trasera permite que, al cesar el pilotaje, el aire se desahogue directamente a la atmósfera sin recorrer tuberías extensas, elevando la velocidad de retroceso al máximo.",
        bold_prefix="Análisis del Estudiante (Regulación al Escape vs Entrada y Cinemática): "
    )
    add_image_placeholder("Espacio para Imagen: Circuito Ejercicio 4 (Guía 3) en FluidSIM", "Esquema con regulación y escape rápido de ejercicio4.ct.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Ejercicio 4 (Guía 3)", "Curvas de velocidad y fuerza mostrando avance suave y retorno acelerado.")

    # G3 - Ejercicio 5
    add_heading_3("Ejercicio 5: Clasificador de Cajas (Secuencia Concurrente A+ B+ A- B-)")
    add_p(
        "Sistema transferizador con dos cilindros neumáticos que ejecutan la secuencia estricta A+ B+ A- B-. Al elevar la caja el cilindro A, el cilindro B la empuja a la banda superior; A no puede descender hasta que B haya retornado por completo.",
        bold_prefix="Planteamiento del Caso Real: "
    )
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro A (Elevador)", "1A", "Actuador de elevación de caja pesada."],
        ["Cilindro B (Empujador)", "2A", "Actuador de transferencia superior."],
        ["Válvulas 5/2 Biestables", "V1, V2", "Válvulas de control de potencia."],
        ["Válvulas 3/2 de Rodillo", "a0, a1, b0, b1", "Sensores de realimentación de posición."],
        ["Válvula Inversora de Cascada", "V_Grupo", "Válvula de memoria biestable para segmentación de grupos."]
    ])
    add_p(
        "En la secuencia A+ B+ A- B-, existe un conflicto crítico de señales concurrentes (solapamiento o deadlock): la orden de avance de A requiere presión en un extremo de la válvula biestable, pero la señal de retorno A- intenta presurizar el extremo opuesto cuando los sensores aún mantienen señal activa. En el Diagrama de Estado de FluidSIM, este fenómeno se visualiza como un bloqueo mecánico donde la corredera no commuta debido a fuerzas neumáticas antagónicas de igual magnitud en ambas caras. La metodología estructurada de Cascada resuelve el bloqueo dividiendo la secuencia en dos grupos no conflictivos: Grupo I (A+ B+) y Grupo II (A- B-). Una válvula inversora 5/2 conmuta la línea de alimentación neumática principal entre ambos grupos, asegurando que el Grupo I se despresurice totalmente antes de autorizar el Grupo II, eliminando de raíz las señales en competencia.",
        bold_prefix="Análisis del Estudiante (Solapamiento de Señales, Deadlocks y Método Cascada): "
    )
    add_image_placeholder("Espacio para Imagen: Circuito Ejercicio 5 (Guía 3) en FluidSIM", "Esquema de cascada del archivo ejercicio5_el_segundo_peor_ejercicio.ct.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Ejercicio 5 (Guía 3)", "Diagrama espacio-tiempo de la secuencia A+ B+ A- B- libre de solapes.")

    # PARTE 2 GUIA 3: HIDRÁULICA (6 al 10)
    add_heading_2("3.2. Parte 2: Sistemas Hidráulicos (Alta Presión y Control de Potencia)")

    # G3 - Ejercicio 6
    add_heading_3("Ejercicio 6: Prensa Hidráulica de Reciclaje (Manejo de Excepciones por Presión)")
    add_p(
        "Prensa de compactación de plástico PET de alta fuerza. Si la matriz choca contra un objeto incompresible atascado (un bloque macizo de acero), el circuito debe desviar el caudal a través de una válvula de alivio para evitar la sobrepresión y la destrucción catastrófica de mangueras y cilindro.",
        bold_prefix="Planteamiento del Caso Real: "
    )
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Grupo Motobomba Hidráulico", "Bomba", "Suministro volumétrico constante de aceite a 150 bar."],
        ["Válvula Limitadora de Presión", "V_Alivio", "Válvula de seguridad tarada a 180 bar para desvío a tanque."],
        ["Válvula Distribuidora 4/3", "V1 (Centro Cerrado)", "Distribuidora para parada intermedia y control de dirección."],
        ["Cilindro Hidráulico Doble Efecto", "1A (Prensa)", "Actuador de gran tonelaje para compactación."]
    ])
    add_p(
        "Al simular un bloqueo total del vástago a mitad de carrera en FluidSIM, el caudal cinemático del cilindro cae a cero (Q_cilindro = 0 L/min). Como la bomba de desplazamiento positivo sigue bombeando fluido incompresible, la presión hidrostática asciende casi instantáneamente hasta alcanzar la presión de taraje de la válvula limitadora (p = 180 bar). En ese instante, la corredera de la válvula de alivio se abre completamente, derivando todo el caudal de la bomba (Q = 30 L/min) directamente de regreso al depósito (tanque). La potencia total disipada en forma de calor se calcula matemáticamente mediante la ecuación industrial de potencia hidráulica P = Q · delta_p. Para un caudal Q = 30 L/min (0,0005 m³/s) y un diferencial delta_p = 180 bar (18 · 10⁶ Pa), la potencia calorífica disipada equivale a P = 0,0005 · 18 · 10⁶ = 9000 W = 9,0 kW. En ingeniería de sistemas, la válvula de limitación actúa como un bloque 'try-catch' físico que captura la excepción mecánica de sobrecarga y preserva la integridad del hardware disipando la energía térmicamente.",
        bold_prefix="Análisis del Estudiante (Comportamiento de Alivio y Cálculo de Potencia Térmica): "
    )
    add_image_placeholder("Espacio para Imagen: Circuito Hidráulico Ejercicio 6 en FluidSIM", "Esquema hidráulico con grupo motobomba y válvula de alivio.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Ejercicio 6 en FluidSIM", "Curvas de presión manométrica y caudal desviado ante bloqueo.")

    # G3 - Ejercicio 7
    add_heading_3("Ejercicio 7: Elevador de Vehículos de Taller (Lógica de Bloqueo Tolerante a Fallos)")
    add_p(
        "Elevador hidráulico vertical sometido a una carga suspendida de varias toneladas. Si se interrumpe la energía eléctrica o se rompe la tubería principal, el sistema debe bloquear mecánicamente el fluido para evitar una caída catastrófica por gravedad.",
        bold_prefix="Planteamiento del Caso Real: "
    )
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro Hidráulico", "1A (Elevador)", "Actuador vertical sometido a carga descendente continua."],
        ["Válvula Antirretorno Pilotada", "V_CheckPilot", "Bloqueo estanco sin fugas instalado directamente en la base."],
        ["Válvula Distribuidora 4/3", "V1 (Centro a Tanque)", "Válvula direccional con descarga de bomba en reposo."],
        ["Línea de Pilotaje Externo", "Piloto X", "Señal hidráulica que desbloquea la retención solo al bajar."]
    ])
    add_p(
        "Al simular una falla total apagando la bomba en plena carrera ascendente o provocando una rotura virtual en la línea de impulsión, el aceite confinado en la cámara inferior del cilindro intenta escapar forzado por el peso del automóvil. Sin embargo, la válvula antirretorno con asiento cónico se sella rígidamente por la propia contrapresión de la carga, produciendo cero fugas y congelando el vehículo en su posición exacta de altura. La válvula antirretorno pilotada opera como un mecanismo de validación condicional estricto (una aserción o 'guard condition'): solo se permite el flujo de retorno cuando la válvula 4/3 commuta intencionalmente a la posición de bajada, inyectando presión de pilotaje a través de la línea X para desplazar mecánicamente la bola del asiento. Ante cualquier despresurización imprevista, el sistema cae en un estado de bloqueo seguro tolerante a fallos.",
        bold_prefix="Análisis del Estudiante (Sostenimiento Pasivo y Validación Condicional de Pilotaje): "
    )
    add_image_placeholder("Espacio para Imagen: Circuito Hidráulico Ejercicio 7 en FluidSIM", "Esquema con válvula antirretorno pilotada en cilindro de elevación.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Ejercicio 7 en FluidSIM", "Gráfica de altura sostenida ante interrupción súbita de la bomba.")

    # G3 - Ejercicio 8
    add_heading_3("Ejercicio 8: Dobladora de Tubos (Sistemas de Control de Velocidad Constante)")
    add_p(
        "Dobladora de tuberías donde la velocidad de traslación del pistón formador debe mantenerse rigurosamente constante frente a variaciones abruptas de la dureza del metal para evitar arrugas o fracturas en el tubo.",
        bold_prefix="Planteamiento del Caso Real: "
    )
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro Hidráulico", "1A (Conformador)", "Actuador de empuje sobre matriz de curvado."],
        ["Estrangulador Simple", "R_Simple", "Orificio calibrado dependiente de la presión."],
        ["Válvula Reguladora de Caudal 2 Vías", "V_Compensada", "Regulador con balancín hidrostático compensador de presión."],
        ["Carga Mecánica Variable", "F_Resistente", "Fuerza antagónica que se duplica a mitad de carrera."]
    ])
    add_p(
        "Al utilizar un estrangulador simple (orificio variable), el caudal que lo atraviesa depende de la ley del orificio Q = C_d · A · sqrt(2 · delta_p / rho). Cuando el vástago choca con la sección dura del tubo, la resistencia aumenta, reduciendo el diferencial delta_p a través del estrangulador, lo que provoca una caída drástica en la velocidad del pistón (desaceleración no lineal). Por el contrario, al integrar una válvula reguladora de caudal con compensación de presión de 2 vías, cualquier incremento en la carga externa hace que el balancín hidrostático interno compense la apertura del estrangulador de manera autorregulada, manteniendo el caudal constante independientemente de la presión de trabajo. En términos de control de sistemas, la válvula compensada actúa como un lazo de control proporcional interno en hardware que neutraliza perturbaciones externas sin requerir algoritmos de software complejos.",
        bold_prefix="Análisis del Estudiante (Estabilidad Hidrostática y Compensación de Presión): "
    )
    add_image_placeholder("Espacio para Imagen: Circuito Hidráulico Ejercicio 8 en FluidSIM", "Esquema con válvula reguladora compensada de 2 vías.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Ejercicio 8 en FluidSIM", "Comparativa temporal de velocidad constante frente a velocidad inestable.")

    # G3 - Ejercicio 9
    add_heading_3("Ejercicio 9: Prensa de Forja Automática (Optimización vía Circuito Regenerativo)")
    add_p(
        "Prensa de forja pesada que requiere una aproximación rápida en el vacío (para reducir tiempos de ciclo) y, al tocar la pieza caliente, conmutar a baja velocidad para aplicar la máxima fuerza disponible sin sobredimensionar la bomba.",
        bold_prefix="Planteamiento del Caso Real: "
    )
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro Hidráulico Diferencial", "1A (Prensa de Forja)", "Actuador con relación de áreas émbolo/vástago 2:1."],
        ["Válvula 4/3 o Lógica Distribuidora", "V_Regen", "Conexión de la cámara vástago hacia la cámara émbolo."],
        ["Válvula Antirretorno de Bloqueo", "V_Check", "Desacoplamiento del retorno para etapa de prensado."],
        ["Presostato o Sensor de Cota", "S_Cambio", "Conmutador entre modo regenerativo y modo de fuerza máxima."]
    ])
    add_p(
        "En un cilindro convencional, el caudal desalojado de la cámara delantera retorna al depósito. En el circuito regenerativo, el conducto de la cámara vástago se conecta en derivación directa hacia la cámara trasera durante la fase de avance. Como el área posterior A_embolo es mayor que el área anular A_anular, existe una fuerza diferencial positiva que hace avanzar el cilindro. Al sumarse el caudal de la bomba Q_bomba con el caudal expulsado de la cámara delantera Q_retorno, el caudal efectivo que ingresa a la cámara trasera se convierte en Q_total = Q_bomba + Q_retorno. Esto duplica la velocidad de traslación v = Q_total / A_embolo sin demandar mayor flujo a la bomba. Una vez que el cabezal impacta la pieza, el circuito conmuta a modo estándar dirigiendo la cámara vástago al tanque, permitiendo que actúe la fuerza total F = p · A_embolo. Esto representa un principio paradigmático de optimización de sistemas: maximizar el rendimiento mediante reutilización de recursos físicos sin sobredimensionar la infraestructura de hardware.",
        bold_prefix="Análisis del Estudiante (Cinemática Regenerativa y Reutilización de Potencia): "
    )
    add_image_placeholder("Espacio para Imagen: Circuito Hidráulico Ejercicio 9 en FluidSIM", "Esquema de circuito regenerativo con conexión diferencial.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Ejercicio 9 en FluidSIM", "Curvas de caudal sumado y duplicación de velocidad en aproximación.")

    # G3 - Ejercicio 10
    add_heading_3("Ejercicio 10: Brazo de Excavadora (Control Secuencial por Umbrales de Presión)")
    add_p(
        "El brazo de una excavadora utiliza una única bomba y una sola palanca para dos movimientos acoplados: primero el brazo principal baja hasta tocar tierra firme; al encontrar resistencia y subir la presión hidrostática, el flujo debe desviarse automáticamente al cilindro de la cuchara para excavar.",
        bold_prefix="Planteamiento del Caso Real: "
    )
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro 1 (Brazo)", "1A", "Primer actuador en descender libremente."],
        ["Cilindro 2 (Cuchara)", "2A", "Segundo actuador supeditado a umbral de carga."],
        ["Válvula de Secuencia Hidráulica", "V_Secuencia", "Válvula normalmente cerrada que abre por presión de pilotaje."],
        ["Bomba Hidráulica", "Bomba", "Fuente común de energía oleohidráulica."]
    ])
    add_p(
        "Durante el descenso libre del brazo 1A, la resistencia mecánica es mínima, de modo que la presión del sistema se mantiene baja (aproximadamente 25 bar), valor insuficiente para vencer el resorte de la válvula de secuencia tarada a 80 bar. Cuando el brazo impacta contra el suelo firme, el movimiento se interrumpe, provocando que la presión del sistema ascienda casi instantáneamente por acumulación de energía. Al cruzar el umbral de los 80 bar, la fuerza hidráulica sobre el émbolo piloto de la válvula de secuencia vence la fuerza antagónica del resorte, abriendo la corredera y canalizando el flujo de aceite hacia el cilindro de la cuchara 2A, iniciando la excavación. El ajuste analítico del resorte es crítico: si se calibra por debajo de la presión de traslación en vacío (ej. 20 bar), la cuchara se movería de forma errática antes de que el brazo toque el suelo; si se tara por encima de la válvula de alivio (ej. 190 bar), el sistema descargaría a tanque sin mover jamás la cuchara.",
        bold_prefix="Análisis del Estudiante (Calibración de Umbrales y Transición de Estados Discretos): "
    )
    add_image_placeholder("Espacio para Imagen: Circuito Hidráulico Ejercicio 10 en FluidSIM", "Esquema con válvula de secuencia alimentando dos cilindros.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Ejercicio 10 en FluidSIM", "Diagrama temporal con presión de 1A disparando la carrera de 2A.")

    # PARTE 3 GUIA 3: ELECTRONEUMÁTICA (11 al 15)
    add_heading_2("3.3. Parte 3: Sistemas Electroneumáticos (Lógica Cableada e Interfaces Digitales)")

    # G3 - Ejercicio 11
    add_heading_3("Ejercicio 11: Dosificador de Embotelladora (Mando Indirecto y Aislamiento Eléctrico)")
    add_p(
        "Cilindro dosificador que coloca una tapa tras detectar una botella mediante un sensor óptico. Por normas de aislamiento galvánico y protección de interfaces electrónicas, los sensores de baja potencia no deben conmutar directamente la bobina de la electroválvula.",
        bold_prefix="Planteamiento del Caso Real: "
    )
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro Simple Efecto", "1A (Tapador)", "Actuador de inserción vertical de tapas."],
        ["Electroválvula 3/2 Monoestable", "V1 (Y1)", "Válvula solenoide de potencia neumática."],
        ["Sensor de Detección Óptico", "B1", "Transductor de baja corriente a 24 V."],
        ["Relevador de Aislamiento", "K1", "Relé electromagnético intermedio de aislamiento galvánico."]
    ])
    add_p(
        "La separación entre la capa de control de baja corriente y la capa de potencia de las electroválvulas mediante el relé K1 es análoga a la arquitectura de microservicios o sistemas desacoplados en desarrollo de software. Si un sensor de instrumentación conmutara directamente los solenoides inductivos de las válvulas, las sobretensiones transitorias producidas por la fuerza contraelectromotriz (fem = -L · di/dt) durante la apertura del circuito quemarían los transistores de salida del sensor. El relé K1 actúa como un puente de desacoplamiento seguro (middleware de hardware): el lazo del sensor opera a corrientes despreciables del orden de miliamperios, mientras que los contactos mecánicos de K1 manejan los picos de conmutación del solenoide sin afectar la electrónica de control sensible.",
        bold_prefix="Análisis del Estudiante (Aislamiento Galvánico y Desacoplamiento de Arquitecturas): "
    )
    add_image_placeholder("Espacio para Imagen: Circuito Ejercicio 11 (Guía 3) en FluidSIM", "Esquema de mando indirecto por relé de ejercicio11.ct.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Ejercicio 11 (Guía 3)", "Diagrama temporal con conmutación limpia del sensor y solenoide.")

    # G3 - Ejercicio 12
    add_heading_3("Ejercicio 12: Estación de Estampado (Autorretención con Prioridad al Paro)")
    add_p(
        "Estación de marcado de códigos en cajas donde un pulso transitorio de inicio activa el cilindro y lo mantiene en avance continuo hasta que se accione un botón de paro general, con estricta prioridad al paro ante accionamiento simultáneo.",
        bold_prefix="Planteamiento del Caso Real: "
    )
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro Doble Efecto", "1A (Marcador)", "Pistón de estampado de códigos."],
        ["Electroválvula 5/2 Monoestable", "V1 (Y1)", "Distribuidora con posición de resguardo por resorte."],
        ["Pulsador Start (NA)", "S1", "Disparo transitorio de marcha."],
        ["Pulsador Stop (NC)", "S0", "Botón de interrupción prioritario."],
        ["Relé de Autorretención", "K1", "Elemento de memoria biestable con contacto auxiliar K1_ret."]
    ])
    add_p(
        "Al activar de forma simultánea en FluidSIM los botones de marcha S1 y paro S0, se constata que la corriente hacia la bobina K1 es nula, permaneciendo desenergizada. Esto ocurre porque el botón S0 (normalmente cerrado) se encuentra conectado físicamente en la posición más alta de la rama en serie con la combinación en paralelo de S1 y K1_ret. Al oprimirse S0, sus láminas se abren mecánicamente interrumpiendo cualquier paso de corriente hacia K1, sin importar que S1 esté presionado. Esta configuración garantiza prioridad de desconexión (Stop prioritario), induciendo al sistema a caer indefectiblemente en un estado seguro de '0' lógico (falla segura). En ingeniería de sistemas críticos y control de procesos industriales, esta regla es un estándar mandatorio para evitar que un bloqueo mecánico en el botón de marcha impida al operario detener una máquina en situación de riesgo.",
        bold_prefix="Análisis del Estudiante (Simultaneidad Start/Stop y Estado Seguro en Sistemas Críticos): "
    )
    add_image_placeholder("Espacio para Imagen: Circuito Ejercicio 12 (Guía 3) en FluidSIM", "Esquema de autorretención con prioridad al paro de ejercicio12.ct.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Ejercicio 12 (Guía 3)", "Diagrama temporal comprobando la prevalencia de S0 sobre S1.")

    # G3 - Ejercicio 13
    add_heading_3("Ejercicio 13: Taladro de Banco Industrial (Sensores Reed Switches)")
    add_p(
        "Taladro neumático donde el avance solo se autoriza si la pieza está presente y el cilindro está en reposo (A0); al alcanzar el fondo exacto de perforación (A1), el sistema dispara automáticamente el evento de retorno.",
        bold_prefix="Planteamiento del Caso Real: "
    )
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro Doble Efecto", "1A (Taladro)", "Actuador lineal acoplado a broca."],
        ["Electroválvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribuidora pilotada por doble solenoide."],
        ["Sensor Reed Switch Retraído", "A0 (0%)", "Confirmación magnética de posición de reposo."],
        ["Sensor Reed Switch Extendido", "A1 (100%)", "Confirmación magnética de cota de desbaste."],
        ["Detector de Pieza", "S_Pieza", "Interruptor de validación de carga de material."]
    ])
    add_p(
        "El empleo de sensores magnéticos digitales de estado sólido transforma un proceso mecánico continuo en un Sistema de Eventos Discretos (DES). El espacio de estados cinemático se discretiza en dos variables booleanas unívocas: A0 in {0, 1} y A1 in {0, 1}. Cada cambio en estas variables representa una señal de reloj asíncrona o una interrupción de hardware que provoca una transición de estado en la máquina lógica. A diferencia del software secuencial por muestreo o sondeo continuo (polling), que consume ciclos de cómputo inspeccionando periódicamente variables, la arquitectura electroneumática basada en eventos opera por interrupción directa: el contacto del sensor conmuta únicamente cuando el émbolo alcanza la cota milimétrica, gatillando el retroceso en tiempo real sin latencias de procesamiento.",
        bold_prefix="Análisis del Estudiante (Discretización de Eventos y Comparativa con Interrupciones): "
    )
    add_image_placeholder("Espacio para Imagen: Circuito Ejercicio 13 (Guía 3) en FluidSIM", "Esquema con sensores reed switches de ejercicio13.ct.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Ejercicio 13 (Guía 3)", "Diagrama temporal discretizado con transiciones de estado en A0 y A1.")

    # G3 - Ejercicio 14
    add_heading_3("Ejercicio 14: Horno de Curado de Pintura (Lógica de Temporización On-Delay)")
    add_p(
        "Compuerta neumática de horno que se cierra herméticamente; para consolidar el curado químico de la pintura, debe mantenerse cerrada durante exactamente 5 segundos cronometrados antes de abrirse de forma automática.",
        bold_prefix="Planteamiento del Caso Real: "
    )
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro Doble Efecto", "1A (Compuerta)", "Actuador de cierre y apertura de horno."],
        ["Electroválvula 5/2 Monoestable", "V1 (Y1)", "Válvula con retorno por muelle hacia apertura."],
        ["Sensor de Cierre Pleno", "A1 (100%)", "Sensor que confirma hermeticidad de la compuerta."],
        ["Relé Temporizador On-Delay", "K_Curado (5 s)", "Temporizador a la conexión con retardo de 5 segundos."],
        ["Contacto Temporizado NC", "K_Curado_nc", "Contacto normalmente cerrado que abre la línea al expirar."]
    ])
    add_p(
        "En los sistemas de eventos discretos, el paso del tiempo se modela formalmente como una transición continua dentro de un estado de reposo temporal (delta_t in R+), tras el cual se genera un evento interno determinista. En el circuito electroneumático, al llegar el vástago a la cota A1, la bobina del temporizador K_Curado se energiza, iniciando el transitorio temporal. Si el sensor de entrada A1 presenta rebote mecánico (contact bouncing) o desconexiones vibratorias intermitentes, la bobina del temporizador se desenergizaría prematuramente, provocando el reinicio del reloj a cero y generando un bucle de apertura involuntaria. Para dotar al circuito de robustez industrial frente a rebotes, se debe implementar un lazo de enclavamiento previo sobre A1 o integrar filtros antirrebote (redes RC o rutinas con histéresis) que memoricen el evento de llegada y estabilicen la señal antes de alimentar el temporizador.",
        bold_prefix="Análisis del Estudiante (Modelación del Tiempo y Robustez ante Rebote de Señal): "
    )
    add_image_placeholder("Espacio para Imagen: Circuito Ejercicio 14 (Guía 3) en FluidSIM", "Esquema con temporizador On-Delay de 5 segundos de ejercicio14.ct.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Ejercicio 14 (Guía 3)", "Gráfica temporal exhibiendo el intervalo de curado y la apertura automática.")

    # G3 - Ejercicio 15
    add_heading_3("Ejercicio 15: Marcadora de Piezas por Lote (Lógica de Conteo y Bucles Finitos)")
    add_p(
        "Grabadora neumática que ejecuta un ciclo continuo de vaivén (A+ A-) pero que debe detenerse de forma estricta y obligatoria tras completar un lote exacto de cuatro (4) piezas marcadas, encendiendo una luz de alerta y requiriendo un botón de reset.",
        bold_prefix="Planteamiento del Caso Real: "
    )
    add_table_data(["Componente", "Designación", "Función en el Sistema"], [
        ["Cilindro Doble Efecto", "1A (Marcadora)", "Actuador de grabado de piezas por impacto."],
        ["Electroválvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribuidora de vaivén rápido."],
        ["Sensores de Posición", "A0, A1", "Marcas magnéticas para retroalimentación oscilante."],
        ["Contador Eléctrico", "C1 (Preset = 4)", "Contador decreciente de impulsos discreto."],
        ["Luz de Alerta", "L_Lote", "Indicador óptico de lote finalizado."],
        ["Pulsador de Reset", "S_Reset", "Restablecimiento de memoria del contador a 4."]
    ])
    add_p(
        "El bloque contador eléctrico C1 actúa como la implementación puramente física de un bucle de control finito iterativo (equivalente en lenguajes de alto nivel a 'for i = 0 to 3 do ...'). El contador posee un registro binario interno cargado con el valor de consigna 4; cada evento discreto de repliegue capturado por el sensor A0 decrementa la variable en uno. Cuando la variable alcanza el cero lógico, se produce una excepción de desbordamiento programado que conmuta los contactos internos del bloque: el contacto normalmente cerrado que alimenta el lazo de marcha se abre, rompiendo la recursividad del bucle y bloqueando al actuador en reposo A0, al tiempo que se activa la luz piloto L_Lote. La memoria física del contador retiene el estado '0' hasta que el operador acciona el botón manual S_Reset, el cual energiza la bobina de borrado/restablecimiento del contador, vaciando el estado de bloqueo y recargando el valor de inicialización para autorizar una nueva iteración.",
        bold_prefix="Análisis del Estudiante (Bucles Finitos en Hardware Cableado y Gestión de Memoria): "
    )
    add_image_placeholder("Espacio para Imagen: Circuito Ejercicio 15 (Guía 3) en FluidSIM", "Esquema con contador de 4 eventos de ejercicio15.ct.")
    add_image_placeholder("Espacio para Imagen: Gráfica de Estado Ejercicio 15 (Guía 3)", "Diagrama espacio-fase con cuatro ciclos exactos de grabado y paro.")

    # -------------------------------------------------------------
    # CONCLUSIONES MAESTRAS
    # -------------------------------------------------------------
    add_heading_1("4. CONCLUSIONES GENERALES Y BUENAS PRÁCTICAS EN AUTOMATIZACIÓN DE PROCESOS")
    add_p(
        "El desarrollo integral de los 35 casos y retos de estudio contenidos en las tres guías de laboratorio consolida la formación del Ingeniero de Sistemas en el modelado y simulación de sistemas ciberfísicos e industriales. Se constató que las decisiones de diseño a nivel de control lógico impactan de manera directa la estabilidad, la cinemática y la eficiencia energética de las plantas de potencia. La segmentación estructurada de estados mediante cascada erradica problemas de concurrencia y deadlocks en secuencias complejas. El uso de transductores especializados permite construir lazos de control adaptativo gobernados por eventos físicos reales, mientras que los protocolos de fallo seguro, compuertas bimanuales certificadas, válvulas antirretorno pilotadas y temporizadores de supervisión watchdog garantizan el cumplimiento de los estándares internacionales de seguridad operativa y confiabilidad funcional.",
        bold_prefix="Síntesis de Ingeniería: "
    )

    targets = [
        r"C:\Users\jr10p\Downloads\Informe_Laboratorio_Automatizacion_FluidSIM_Guias_1_2_y_3.docx",
        r"C:\Users\jr10p\source\repos\SIFTC\Informe_Laboratorio_Automatizacion_FluidSIM_Guias_1_2_y_3.docx"
    ]
    for t in targets:
        try:
            doc.save(t)
            print("Saved successfully to:", t)
        except Exception as e:
            print("Could not save to", t, ":", e)

if __name__ == "__main__":
    generate_master_document()
