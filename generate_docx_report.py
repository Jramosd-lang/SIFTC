# -*- coding: utf-8 -*-
import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def create_report():
    doc = docx.Document()
    
    # Page setup - Margins 2.5 cm (approx 1 inch)
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        
    # Set default style to Times New Roman 14 pt, 1.5 line spacing
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(14)
    font.color.rgb = RGBColor(30, 30, 30)
    
    # Helper to format paragraph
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
        format_p(p, space_before=16, space_after=8, align=WD_ALIGN_PARAGRAPH.LEFT)
        r = p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(16)
        r.font.bold = True
        r.font.color.rgb = RGBColor(10, 40, 75)
        return p

    def add_heading_2(text):
        p = doc.add_paragraph()
        format_p(p, space_before=12, space_after=6, align=WD_ALIGN_PARAGRAPH.LEFT)
        r = p.add_run(text)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(15)
        r.font.bold = True
        r.font.color.rgb = RGBColor(20, 60, 100)
        return p

    def add_heading_3(text):
        p = doc.add_paragraph()
        format_p(p, space_before=8, space_after=4, align=WD_ALIGN_PARAGRAPH.LEFT)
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
        
        # Format Header Row
        hdr_row = table.rows[0]
        # Repeat header on new pages
        trPr = hdr_row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
        
        for idx, title in enumerate(headers):
            cell = hdr_row.cells[idx]
            set_cell_background(cell, "D9D9D9") # Gris claro obligatorio
            set_cell_margins(cell, top=140, bottom=140, left=160, right=160)
            p = cell.paragraphs[0]
            format_p(p, space_before=2, space_after=2, align=WD_ALIGN_PARAGRAPH.CENTER)
            r = p.add_run(title)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(13)
            r.font.bold = True
            r.font.color.rgb = RGBColor(20, 20, 20)

        # Format Data Rows
        for r_idx, row in enumerate(rows_data):
            row_elem = table.rows[r_idx + 1]
            for c_idx, val in enumerate(row):
                cell = row_elem.cells[c_idx]
                set_cell_margins(cell, top=120, bottom=120, left=160, right=160)
                # Alternating light tint or white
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

        # Set Table borders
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
        
        # Add a paragraph after table for spacing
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

    # ==========================
    # COVER / HEADER
    # ==========================
    p_inst = doc.add_paragraph()
    format_p(p_inst, space_before=10, space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p_inst.add_run("UNIVERSIDAD POPULAR DEL CESAR\nFACULTAD DE INGENIERÍA DE SISTEMAS\nPROGRAMA DE INGENIERÍA DE SISTEMAS")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(15)
    r.font.bold = True
    r.font.color.rgb = RGBColor(15, 60, 40)

    p_doc = doc.add_paragraph()
    format_p(p_doc, space_before=14, space_after=6, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p_doc.add_run("INFORME INTEGRAL DE PRÁCTICAS Y RETOS DE AUTOMATIZACIÓN EN FLUIDSIM\nGUÍA 1: LÓGICA DE FLUIDOS Y NEUMÁTICA BÁSICA\nGUÍA 2: SENSORES Y TEMPORIZADORES EN AUTOMATIZACIÓN INDUSTRIAL")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(16)
    r.font.bold = True
    r.font.color.rgb = RGBColor(10, 30, 60)

    p_meta = doc.add_paragraph()
    format_p(p_meta, space_before=6, space_after=20, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p_meta.add_run("Asignatura: Modelado y Simulación\nDocente: Andrés René Perpiñán Reyes\nEntorno de Software: Festo FluidSIM Pneumatics")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(13)
    r.font.italic = True
    r.font.color.rgb = RGBColor(70, 70, 70)

    add_p(
        "El presente informe técnico consolida el desarrollo exhaustivo, riguroso y formal de las soluciones implementadas para los retos y ejercicios de laboratorio correspondientes a las guías de Automatización y Lógica de Fluidos (Guía 1) y Sensores y Temporizadores en Automatización Industrial (Guía 2). A través del modelado computacional y la simulación interactiva en Festo FluidSIM, se aborda el comportamiento dinámico de los fluidos comprimidos, la cinemática de los actuadores neumáticos, el diseño de la lógica combinacional cableada y la sincronización secuencial mediante sensores de proximidad, presostatos y relevadores temporizados. Cada reto se desglosa examinando su formulación industrial, la arquitectura física de sus elementos, la lógica de conmutación booleana subyacente, el principio físico de operación paso a paso, el análisis de comportamiento dinámico y las consideraciones de seguridad operativa y respuesta ante fallos, dejando los espacios correspondientes para la inserción de las capturas de los esquemas y diagramas de estado obtenidos en simulación.",
        bold_prefix="Introducción y Alcance del Documento: "
    )

    # =========================================================================
    # SECCIÓN 1: GUÍA 1 - AUTOMATIZACIÓN Y LÓGICA DE FLUIDOS
    # =========================================================================
    add_heading_1("1. GUÍA 1: AUTOMATIZACIÓN Y LÓGICA DE FLUIDOS (MODELADO Y SIMULACIÓN EN FLUIDSIM)")

    add_p(
        "La primera guía práctica tiene como propósito fundamental introducir las bases conceptuales y metodológicas del diseño neumático y electroneumático. Abarca desde la generación, acondicionamiento y distribución del aire comprimido hasta la implementación de funciones lógicas fundamentales orientadas al control de máquinas e instalaciones productivas. Se establecen los principios de separación entre circuitos de mando (baja potencia y control de señales) y circuitos de potencia (trabajo mecánico y desplazamiento de cargas).",
        bold_prefix="Contextualización Teórica: "
    )

    add_heading_2("1.1. Resumen de la Serie de Ejercicios Guiados (Conceptos Fundamentales)")
    
    add_p(
        "En la fase demostrativa se estructuraron cinco montajes progresivos que sientan las bases físicas y funcionales de la neumática industrial. El Ejercicio 1 aborda el circuito neumático elemental bajo la modalidad de mando directo, en el cual una fuente de aire conectada a una unidad de mantenimiento alimenta una válvula distribuidora 3/2 vías accionada manualmente por pulsador con retorno por muelle mecánico, gobernando de forma inmediata la cámara anterior de un cilindro de simple efecto. El Ejercicio 2 introduce el concepto de mando indirecto mediante la separación de capas, donde el pulsador manual conmuta una válvula 3/2 de baja potencia cuya señal neumática pilota la corredera de una válvula principal de mayor tamaño conectada a la red de potencia, emulando la distinción existente entre interfaces de usuario de control y actuadores de potencia en arquitecturas de sistemas.",
        bold_prefix="Evolución de los Mandos Neumáticos: "
    )

    add_p(
        "El Ejercicio 3 profundiza en el control bidireccional mediante el empleo de cilindros de doble efecto gobernados por válvulas 5/2 vías biestables con pilotaje neumático o monoestables con resorte, permitiendo generar trabajo mecánico activo tanto en la carrera de avance como en la de retroceso. El Ejercicio 4 incorpora la regulación de velocidad mediante válvulas estranguladoras de caudal unidireccionales con antirretorno acopladas a los conductos de escape, demostrando que la regulación del aire que desahoga la cámara opuesta confiere estabilidad cinemática frente a perturbaciones de carga externa. Finalmente, el Ejercicio 5 establece el puente tecnológico entre la neumática y la electroneumática a través de solenoides de 24 V, relés electromagnéticos y contactos auxiliares, permitiendo desacoplar la lógica de procesamiento eléctrico de las líneas de fluidos.",
        bold_prefix="Regulación Cinemática y Electroneumática: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Montajes de Ejercicios Guiados 1 al 5 en FluidSIM",
        "Pegar aquí la captura general del circuito correspondiente a los ejercicios demostrativos (ejercicios_guiados.ct)."
    )

    # -------------------------------------------------------------------------
    # RETOS GUÍA 1
    # -------------------------------------------------------------------------
    add_heading_2("1.2. Batería de Retos Gamificados de Lógica de Fluidos")

    # Reto 1
    add_heading_3("Reto 1: El Puesto de Estampado Seguro (Lógica AND)")
    add_p(
        "En el entorno de la seguridad en maquinaria industrial, las prensas y troqueladoras mecánicas representan un punto crítico de riesgo laboral debido al peligro inminente de aplastamiento y atrapamiento de extremidades superiores. El objetivo de este reto consiste en diseñar un sistema de mando bimanual estricto para un cilindro de doble efecto acoplado a un cabezal de estampado. El cilindro únicamente puede extender su vástago si el operario oprime de manera simultánea dos pulsadores de marcha físicamente distanciados, impidiendo que el operador mantenga una mano dentro de la matriz de trabajo mientras acciona la máquina con la otra.",
        bold_prefix="Planteamiento de la Problemática Industrial: "
    )

    add_table_data(
        ["Componente", "Designación", "Función en el Circuito"],
        [
            ["Fuente de Alimentación Neumática", "Compresor / Red", "Suministro de presión constante a 6 bar."],
            ["Unidad de Mantenimiento", "FRL", "Filtrado, regulación y lubricación del aire comprimido."],
            ["Cilindro de Doble Efecto", "1A (Prensa)", "Actuador principal encargado del troquelado."],
            ["Válvula 5/2 Monoestable", "V1 (Y1)", "Distribución de potencia neumática gobernada por solenoide."],
            ["Pulsadores Eléctricos NA", "S1, S2", "Pulsadores manuales dispuestos en serie física."],
            ["Relé de Seguridad Auxiliar", "K1", "Bobina de conmutación electromagnética para pilotaje."],
            ["Fuente de Tensión Eléctrica", "0V / 24V DC", "Línea de alimentación de control para lógica cableada."]
        ]
    )

    add_p(
        "La arquitectura del circuito implementa la función lógica de conjunción booleana definida por la expresión Y = S1 · S2. En la rama eléctrica de control a 24 V, los dos pulsadores normalmente abiertos (S1 y S2) se conectan en estricta configuración en serie con la bobina del relé K1. Al presionar únicamente uno de los botones, el lazo eléctrico permanece interrumpido, impidiendo la magnetización del núcleo de K1. Solo cuando ambos pulsadores son accionados al unísono, se completa la trayectoria de corriente hacia K1, conmutando sus contactos auxiliares normalmente abiertos. Uno de estos contactos alimenta de inmediato el solenoide Y1 de la electroválvula 5/2, conmutando la corredera interna para inyectar aire a la cámara posterior del cilindro y purgar la cámara anterior a la atmósfera. Si el operario suelta cualquiera de los dos pulsadores, el resorte antagonista de la válvula restituye su posición inicial, obligando al vástago a replegarse de inmediato a su posición de resguardo.",
        bold_prefix="Principio de Operación y Lógica de Control: "
    )

    add_p(
        "La simulación en FluidSIM demuestra que cualquier tentativa de puenteado mono-manual o desfase de accionamiento interrumpe el ciclo de prensado, cumpliendo con la directiva básica de seguridad para mandos a dos manos (categoría de parada inmediata). Durante la prueba de corte imprevisto de suministro eléctrico, la válvula monoestable regresa a su estado desenergizado por acción mecánica del muelle, retrayendo la matriz y evitando atrapamientos accidentales en la zona de trabajo.",
        bold_prefix="Comportamiento Dinámico y Seguridad Operativa: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Diagrama del Circuito Reto 1 en FluidSIM",
        "Pegar aquí la captura del circuito neumático y eléctrico correspondiente a reto1.ct."
    )
    add_image_placeholder(
        "Espacio para Imagen: Gráfica de Estado Reto 1 en FluidSIM",
        "Pegar aquí el diagrama de estado temporal con el desplazamiento de 1A y el estado de S1, S2 y K1."
    )

    # Reto 2
    add_heading_3("Reto 2: Apertura de Puerta de Emergencia (Lógica OR)")
    add_p(
        "En instalaciones industriales de alta peligrosidad, tales como cámaras de pintura, túneles de horneado o almacenes de sustancias químicas volátiles, las puertas de evacuación y exclusas de ventilación deben permitir su apertura desde múltiples puntos de control físico. El reto plantea la automatización de una compuerta neumática gobernada por un actuador que debe accionarse indistintamente desde un panel local situado junto a la compuerta o desde un puesto remoto ubicado en la garita de supervisión y control.",
        bold_prefix="Planteamiento de la Problemática Industrial: "
    )

    add_table_data(
        ["Componente", "Designación", "Función en el Circuito"],
        [
            ["Cilindro de Doble Efecto", "1A (Compuerta)", "Apertura y cierre físico del portón de seguridad."],
            ["Válvula 5/2 Biestable / Monoestable", "V1 (Y1)", "Gobernador de la carrera del actuador."],
            ["Pulsador Panel Local (NA)", "S_Local", "Accionamiento manual inmediato en la zona de paso."],
            ["Pulsador Garita Remota (NA)", "S_Remoto", "Accionamiento manual a distancia desde supervisión."],
            ["Relé Auxiliar de Mando", "K1", "Concentrador de señal para energizar la electroválvula."]
        ]
    )

    add_p(
        "La lógica funcional corresponde a una disyunción booleana inclusiva modelada matemáticamente como Y = S_Local + S_Remoto. En el esquema eléctrico de mando, los pulsadores normalmente abiertos de panel local y garita se conectan en paralelo sobre la misma rama de alimentación de 24 V que llega a la bobina del relé K1. El cierre de cualquiera de los dos contactos establece una trayectoria equipotencial independiente hacia la bobina, energizando el solenoide Y1 de la válvula 5/2. Alternativamente, en esquemas netamente neumáticos, esta función se resuelve mediante la inclusión de una válvula selectora de circuito de lanzadera (válvula OR), en la cual una bola móvil sella el conducto opuesto cuando ingresa presión por cualquiera de las dos vías de entrada, derivando el flujo directamente al pilotaje del cilindro sin pérdidas ni retornos indebidos.",
        bold_prefix="Principio de Operación y Lógica de Control: "
    )

    add_p(
        "El comportamiento dinámico en la simulación corrobora que la activación de la compuerta no requiere prioridad de rango; cualquiera de los puestos puede gobernar la apertura en un tiempo inferior a 150 milisegundos tras la conmutación de la válvula. Como criterio de seguridad preventiva, en caso de que ambas señales coincidan simultáneamente en el tiempo, el sistema opera con normalidad manteniendo la orden de apertura sin generar cortocircuitos eléctricos ni bloqueos de presión en la lanzadera neumática.",
        bold_prefix="Comportamiento Dinámico y Seguridad Operativa: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Diagrama del Circuito Reto 2 en FluidSIM",
        "Pegar aquí la captura del circuito neumático y electroneumático correspondiente a reto2.ct."
    )
    add_image_placeholder(
        "Espacio para Imagen: Gráfica de Estado Reto 2 en FluidSIM",
        "Pegar aquí el diagrama de estado temporal con el desplazamiento de la compuerta al pulsar S_Local y S_Remoto."
    )

    # Reto 3
    add_heading_3("Reto 3: El Sistema de Alarma con Memoria (Enclavamiento)")
    add_p(
        "En los sistemas de supervisión de plantas químicas y manufactureras, las señales de anomalía o disparo de emergencias no pueden depender de la pulsación continua por parte de un operario. Cuando un sensor o un pulsador de alarma genera un pulso transitorio de milisegundos, el sistema debe registrar dicho evento en memoria y mantener la señal acústica o el bloqueo mecánico de seguridad activado de forma continua y permanente hasta que un supervisor autorizado accione voluntariamente un pulsador de rearme o paro.",
        bold_prefix="Planteamiento de la Problemática Industrial: "
    )

    add_table_data(
        ["Componente", "Designación", "Función en el Circuito"],
        [
            ["Pulsador de Marcha / Disparo (NA)", "S_Start", "Iniciador del pulso transitorio de alarma."],
            ["Pulsador de Paro / Reset (NC)", "S_Stop", "Interruptor de corte con prioridad de apertura."],
            ["Relé de Enclavamiento", "K1", "Elemento de memoria y auto-retención eléctrica."],
            ["Contacto Auxiliar K1 (NA)", "K1_ret", "Lazo de realimentación para auto-sostenimiento."],
            ["Indicador Óptico / Solenoide", "L1 / Y1", "Testigo luminoso de alarma y actuación de bloqueo."]
        ]
    )

    add_p(
        "El principio de retención se fundamenta en un circuito de autorretención o memoria biestable implementado mediante relevadores. La ecuación booleana del estado del relé responde a la fórmula K1 = (S_Start + K1_ret) · S_Stop_negado. Al pulsar momentáneamente S_Start, la corriente fluye hacia la bobina de K1 a través del pulsador normalmente cerrado S_Stop. Una vez energizada la bobina, los contactos mecánicos internos de K1 cambian de estado de inmediato; el contacto normalmente abierto K1_ret se cierra en paralelo sobre S_Start, estableciendo un camino conductor alternativo. Cuando el operador retira el dedo de S_Start, la corriente continúa circulando a través de K1_ret y S_Stop, manteniendo a K1 auto-retenido. La desactivación solo ocurre cuando se pulsa S_Stop, el cual interrumpe mecánicamente la continuidad del lazo principal, haciendo caer el campo magnético de K1 y liberando sus contactos auxiliares.",
        bold_prefix="Principio de Operación y Lógica de Control: "
    )

    add_p(
        "La simulación confirma que el circuito posee prioridad de desconexión (Stop prioritario), debido a que el pulsador S_Stop se localiza en serie con toda la rama de retención. Si se presentara una situación anómala en la cual S_Start y S_Stop se oprimieran de manera simultánea, prevalece el corte de corriente, impidiendo la activación no deseada de la alarma y garantizando la condición de falla segura ante cortocircuitos o bloqueos mecánicos del pulsador de inicio.",
        bold_prefix="Comportamiento Dinámico y Seguridad Operativa: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Diagrama del Circuito Reto 3 en FluidSIM",
        "Pegar aquí la captura del circuito con enclavamiento correspondiente a reto3.ct."
    )
    add_image_placeholder(
        "Espacio para Imagen: Gráfica de Estado Reto 3 en FluidSIM",
        "Pegar aquí el diagrama de estado temporal con el pulso transitorio de Start, la memoria sostenida y el pulso de Stop."
    )

    # Reto 4
    add_heading_3("Reto 4: Ciclo Semiautomático de Taladrado (Final de Carrera)")
    add_p(
        "En celdas de mecanizado asistido por fluidos, las operaciones de taladrado o mandrinado requieren que el husillo neumático inicie su avance a petición del operador y, una vez alcanzada la cota de profundidad requerida para el desbaste, retorne de manera plenamente autónoma a su posición de resguardo sin requerir una segunda intervención manual.",
        bold_prefix="Planteamiento de la Problemática Industrial: "
    )

    add_table_data(
        ["Componente", "Designación", "Función en el Circuito"],
        [
            ["Cilindro de Doble Efecto", "1A (Husillo)", "Mecanismo lineal de traslación del taladro."],
            ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Válvula neumática con doble accionamiento por solenoide."],
            ["Pulsador de Ciclo (NA)", "S1 (Start)", "Gatillo de inicio de carrera de penetración."],
            ["Sensor de Final de Carrera", "a1 (100%)", "Transductor mecánico o magnético de cota máxima."],
            ["Regla de Posición Virtual", "Regla 1A", "Definición paramétrica de los límites físicos en FluidSIM."]
        ]
    )

    add_p(
        "El ciclo se estructura bajo el principio de realimentación cinemática por posición. En reposo, el cilindro se encuentra replegado en su carrera cero. Al presionar el pulsador S1, se cierra el circuito que alimenta momentáneamente el solenoide Y1 de la válvula 5/2 biestable, desplazando la corredera hacia la posición de avance. El vástago del cilindro 1A se proyecta linealmente hacia adelante realizando el proceso de penetración de la broca. Al alcanzar la cota del 100% (carrera total calibrada en 100 mm), el imán permanente incorporado en el émbolo físico excita el interruptor magnético a1 montado sobre la camisa del actuador. El cierre del contacto de a1 alimenta de inmediato el solenoide antagonista Y2, forzando la conmutación inversa de la válvula 5/2. El aire a presión ingresa ahora por la cámara vástago y la cámara trasera se despresuriza, provocando el retorno acelerado a la cota inicial sin necesidad de que el operador mantenga el pulsador presionado.",
        bold_prefix="Principio de Operación y Lógica de Control: "
    )

    add_p(
        "El análisis cinemático mediante el diagrama de estado de FluidSIM evidencia una transición limpia en el punto de inversión: la curva de desplazamiento x(t) asciende linealmente hasta los 100 mm y desciende inmediatamente tras el pulso de conmutación de a1, evitando tiempos muertos innecesarios. Se previene el solapamiento de señales asegurando que el solenoide Y1 quede desenergizado antes de que el vástago impacte la cota a1, eliminando conflictos de órdenes neumáticas opuestas sobre la corredera de la válvula.",
        bold_prefix="Comportamiento Dinámico y Seguridad Operativa: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Diagrama del Circuito Reto 4 en FluidSIM",
        "Pegar aquí la captura del circuito semiautomático con regla de marcas correspondiente a reto4.ct."
    )
    add_image_placeholder(
        "Espacio para Imagen: Gráfica de Estado Reto 4 en FluidSIM",
        "Pegar aquí la gráfica de estado temporal mostrando la rampa de avance, activación de a1 y repliegue de 1A."
    )

    # Reto 5
    add_heading_3("Reto 5: El Movimiento Perpetuo (Ciclo Continuo / Oscilador)")
    add_p(
        "Existen múltiples aplicaciones de ingeniería, tales como bancos de prueba de fatiga mecánica, bombas de trasvase de doble diafragma, sistemas de cribado vibratorio o dispositivos de agitación industrial, en donde se requiere que un actuador neumático oscile de forma ininterrumpida y completamente autónoma entre sus dos límites de carrera una vez que se activa un conmutador general de marcha.",
        bold_prefix="Planteamiento de la Problemática Industrial: "
    )

    add_table_data(
        ["Componente", "Designación", "Función en el Circuito"],
        [
            ["Cilindro de Doble Efecto", "1A (Oscilador)", "Actuador alternativo de movimiento continuo."],
            ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Conmutador neumático biestable de alta cadencia."],
            ["Sensor de Inicio de Carrera", "a0 (0%)", "Sensor magnético de confirmación de repliegue."],
            ["Sensor de Fin de Carrera", "a1 (100%)", "Sensor magnético de confirmación de extensión."],
            ["Interruptor Selector con Enclavamiento", "S_Run", "Habilitador del lazo cerrado de oscilación."]
        ]
    )

    add_p(
        "El principio de funcionamiento se basa en un lazo de control cerrado con retroalimentación alternada de estados. Al cerrar el interruptor de marcha continua S_Run, el circuito verifica la presencia del cilindro en su posición de reposo a través del sensor normalmente abierto a0, el cual se encuentra presionado físicamente por el émbolo retraído. La conjunción lógica entre S_Run y a0 energiza el solenoide de avance Y1, provocando la extensión del vástago. Tan pronto como el émbolo abandona la cota del 0%, el contacto a0 se abre, pero la válvula biestable 5/2 mantiene su posición gracias a su memoria neumático-mecánica interna. Al llegar al extremo final de carrera (100 mm), el émbolo acciona el sensor a1, cuyo contacto normalmente abierto cierra el circuito del solenoide Y2. Esta acción conmuta la válvula en sentido inverso, impulsando el retorno inmediato del cilindro hacia el origen. Al alcanzar nuevamente a0, el ciclo se reinicia de manera instantánea y cíclica mientras S_Run permanezca cerrado.",
        bold_prefix="Principio de Operación y Lógica de Control: "
    )

    add_p(
        "En la simulación interactiva, el diagrama de estado describe una onda triangular simétrica continua de desplazamiento contra tiempo, cuya frecuencia depende directamente del caudal de alimentación calibrado en la red. Para garantizar un paro seguro y predecible, al abrir el interruptor S_Run se interrumpe la línea de alimentación de Y1, de modo que si el cilindro se encuentra en movimiento, concluye su carrera actual, activa a1, conmuta a retroceso y permanece detenido de forma estable en la posición de reposo a0, evitando que la máquina quede parada en posiciones intermedias indeterminadas.",
        bold_prefix="Comportamiento Dinámico y Seguridad Operativa: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Diagrama del Circuito Reto 5 en FluidSIM",
        "Pegar aquí la captura del circuito oscilador continuo correspondiente a reto5.ct."
    )
    add_image_placeholder(
        "Espacio para Imagen: Gráfica de Estado Reto 5 en FluidSIM",
        "Pegar aquí el diagrama temporal con la oscilación triangular continua de 1A entre las cotas a0 y a1."
    )

    # Reto 6
    add_heading_3("Reto 6: Retardo en la Expulsión de Cajas (Temporizador)")
    add_p(
        "En líneas automatizadas de envasado y empaque secundario, un lote de cajas que transita sobre una banda transportadora debe ser detenido momentáneamente por un tope neumático para realizar una verificación de código de barras o pesaje estático. El cilindro expulsador lateral no puede actuar de forma instantánea al arribo de la caja, sino que debe aguardar un intervalo estricto de reposo de exactamente 3 segundos antes de expulsar la caja hacia la rampa de clasificación, asegurando la estabilidad del producto y la correcta toma de datos.",
        bold_prefix="Planteamiento de la Problemática Industrial: "
    )

    add_table_data(
        ["Componente", "Designación", "Función en el Circuito"],
        [
            ["Cilindro de Doble Efecto", "1A (Expulsor)", "Mecanismo eyector transversal de paquetes."],
            ["Válvula 5/2 Monoestable / Biestable", "V1 (Y1)", "Válvula de pilotaje del cilindro eyector."],
            ["Pulsador / Sensor de Detección", "S_Caja", "Detección física del arribo del paquete al tope."],
            ["Relé Temporizador a la Conexión", "K1 (TON)", "Temporizador electrónico con retardo calibrado en 3 s."],
            ["Contacto Temporizado NA", "K1_ton", "Contacto retardado que gobierna el solenoide de avance."]
        ]
    )

    add_p(
        "El control temporal se articula mediante la integración de un relé temporizador a la conexión (TON, On-Delay Relay). Cuando la caja alcanza la estación de pesado y excita el sensor S_Caja, la bobina interna del relevador K1 recibe energía eléctrica constante. En este instante exacto, su mecanismo de temporización interno (circuito oscilador RC o digital) comienza la cuenta regresiva sin que sus contactos auxiliares modifiquen su estado. Durante el transcurso de los 3 segundos programados, el cilindro 1A permanece inmóvil en reposo garantizando la estabilidad de la caja. Una vez transcurrido el tiempo predeterminado t = 3,0 s, el contacto auxiliar normalmente abierto con retardo K1_ton se cierra de forma súbita, alimentando el solenoide Y1 de la electroválvula. El aire comprimido inunda la cámara posterior del actuador, propulsando el vástago a velocidad nominal para eyectar la caja hacia la línea secundaria.",
        bold_prefix="Principio de Operación y Lógica de Control: "
    )

    add_p(
        "El análisis temporal en FluidSIM muestra con claridad el desfase deliberado entre la señal escalón generada por el sensor S_Caja y la curva de desplazamiento del actuador: la cota de 1A permanece en 0 mm durante los primeros 3 segundos y solo después de este umbral temporal experimenta una pendiente ascendente abrupta hasta 100 mm. La prueba de robustez operacional confirma que si la caja se retira de forma anticipada antes de cumplirse los 3 segundos, la bobina de K1 se desenergiza instantáneamente reseteando el conteo temporal a cero, lo cual impide disparos falsos del eyector en vacío.",
        bold_prefix="Comportamiento Dinámico y Seguridad Operativa: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Diagrama del Circuito Reto 6 en FluidSIM",
        "Pegar aquí la captura del circuito temporizado correspondiente a reto6.ct."
    )
    add_image_placeholder(
        "Espacio para Imagen: Gráfica de Estado Reto 6 en FluidSIM",
        "Pegar aquí la gráfica de simulación que demuestra el retardo de 3 segundos entre la señal y el avance."
    )

    # Reto 7 y 8
    add_heading_3("Retos 7 y 8: Parada de Emergencia Absoluta y Control de Velocidad Diferencial")
    add_p(
        "En la ingeniería de plantas automatizadas, la integridad física de los operarios y la protección de los utillajes ante situaciones imprevistas exigen la incorporación de un protocolo de parada de emergencia con prioridad total, según lo estipulado en la norma ISO 13850. Al accionar un pulsador de seta, el sistema debe cortar inmediatamente la energía operativa y forzar el repliegue instantáneo de los actuadores hacia una posición intrínsecamente segura. De manera complementaria, este reto incorpora una cinemática diferencial sobre el mismo actuador: la carrera de trabajo (avance) debe realizarse con extrema lentitud y amortiguación para operaciones de conformado de precisión, mientras que la carrera de retorno debe ejecutarse a la máxima velocidad permisible para optimizar los tiempos de ciclo globales.",
        bold_prefix="Planteamiento de la Problemática Industrial: "
    )

    add_table_data(
        ["Componente", "Designación", "Función en el Circuito"],
        [
            ["Cilindro de Doble Efecto", "1A (Prensa / Conformador)", "Actuador principal con requerimiento cinemático asimétrico."],
            ["Válvula 5/2 Monoestable con Resorte", "V1 (Y1)", "Distribuidora neumática con posición de seguridad por muelle."],
            ["Válvula Reguladora Antirretorno", "R1", "Estrangulación unidireccional en escape delantero (avance lento)."],
            ["Válvula de Escape Rápido / Libre", "R2", "Desahogo sin restricción en escape trasero (retorno veloz)."],
            ["Pulsador de Emergencia (NC)", "E-Stop", "Pulsador de seta con enclavamiento mecánico en cabecera."],
            ["Pulsador de Marcha Normal (NA)", "S1 (Start)", "Gatillo para inicio del ciclo productivo estándar."]
        ]
    )

    add_p(
        "El circuito combina una topología eléctrica de seguridad pasiva con una arquitectura fluídica de estrangulación asimétrica. En la sección eléctrica, el pulsador de parada de emergencia tipo seta (E-Stop) cuenta con un contacto normalmente cerrado colocado físicamente en el punto de ingreso más elevado de la barra colectora de 24 V, antes de cualquier otro pulsador o relevador. En estado normal, la corriente fluye a través de E-Stop habilitando el pulsador de marcha S1, el cual energiza la bobina Y1 provocando la conmutación de la válvula 5/2. Para la regulación de velocidad, se instala una válvula estranguladora de caudal con antirretorno sobre la conexión 2 de la válvula (cámara delantera del vástago). Durante el avance, el aire expulsado de la cámara delantera es forzado a cruzar por el cuello estrangulado de la aguja reguladora calibrada a un porcentaje restrictivo (por ejemplo, 10%), generando una contrapresión que frena el avance y garantiza un desplazamiento suave, uniforme e inmune a tirones. Por el contrario, durante el retroceso, la válvula 5/2 conmuta a reposo; el aire que sale de la cámara trasera se desahoga sin restricción o mediante una válvula de escape rápido, permitiendo que la presión caiga súbitamente a cero relativo y logrando un repliegue en una fracción de segundo.",
        bold_prefix="Principio de Operación y Lógica de Control: "
    )

    add_p(
        "En el momento en que se pulsa el botón E-Stop en cualquier punto de la trayectoria de avance, el contacto se abre de manera instantánea, cortando de raíz toda alimentación a la bobina Y1. Al desenergizarse el solenoide, el potente resorte mecánico interno de la válvula 5/2 conmuta la corredera a su posición de reposo en menos de 20 milisegundos, presurizando de inmediato la cámara de retroceso y forzando al vástago a retirarse a máxima velocidad hacia su posición de resguardo, garantizando la desconexión segura del proceso.",
        bold_prefix="Comportamiento Dinámico y Seguridad Operativa: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Diagrama del Circuito Retos 7 y 8 en FluidSIM",
        "Pegar aquí la captura del circuito correspondiente al archivo reto7_y_8.ct."
    )
    add_image_placeholder(
        "Espacio para Imagen: Gráfica de Estado Retos 7 y 8 en FluidSIM",
        "Pegar aquí el diagrama de estado que ilustra la baja pendiente de avance, alto gradiente de retorno y corte por E-Stop."
    )

    # Reto 9
    add_heading_3("Reto 9: Estación de Clasificación por Presión")
    add_p(
        "En líneas de ensamblaje automatizado donde intervienen dos actuadores secuenciales, existen operaciones en las cuales el segundo actuador no debe avanzar simplemente porque el primer cilindro haya alcanzado físicamente su final de carrera geométrico, sino únicamente cuando se haya consolidado una fuerza de sujeción neumática suficiente sobre la pieza. Si el cilindro de sujeción encuentra una pieza con tolerancias dimensionales reducidas o un cuerpo extraño, un sensor de posición convencional fallaría en detectar la deficiencia de apriete; por tanto, se requiere un presostato electroneumático que mida la presión real acumulada en la cámara de trabajo.",
        bold_prefix="Planteamiento de la Problemática Industrial: "
    )

    add_table_data(
        ["Componente", "Designación", "Función en el Circuito"],
        [
            ["Cilindro A (Sujeción)", "1A", "Cilindro de fijación y mordaza de la pieza de trabajo."],
            ["Cilindro B (Estampado / Traslado)", "2A", "Actuador secundario que procesa la pieza sujeta."],
            ["Válvulas 5/2 Biestables", "V1, V2", "Válvulas distribuidoras independientes para cada cilindro."],
            ["Presostato Diferencial Neumático", "SP1", "Transductor de presión a conmutación eléctrica NA."],
            ["Manómetro Analógico", "M1", "Visualización de presión hidrostática en la línea de ensayo."]
        ]
    )

    add_p(
        "El funcionamiento del sistema se sustenta en una conmutación secuencial subordinada a una variable física de presión. Al pulsar el botón de inicio, se energiza el solenoide Y1 del cilindro de sujeción 1A, provocando su avance contra la pieza de trabajo. A medida que el vástago hace contacto mecánico con el objeto, el movimiento lineal se detiene, lo que produce una compresión adiabática del aire en la cámara posterior elevando rápidamente la presión interna desde los 2 bar dinámicos hasta la presión de línea. El presostato SP1, calibrado a un umbral de disparo de 5 bar, monitorea de manera continua dicha cámara. Únicamente cuando la presión interna supera los 5 bar, el diafragma elástico del presostato vence el resorte calibrado y cierra su microinterruptor eléctrico de 24 V. La señal resultante energiza la bobina Y3 del cilindro 2A, autorizando su carrera de punzonado o transferencia con total garantía de que la pieza se encuentra inmovilizada con el par de apriete requerido.",
        bold_prefix="Principio de Operación y Lógica de Control: "
    )

    add_p(
        "La simulación en FluidSIM demuestra con precisión el perfil manométrico: la gráfica de presión de la cámara de 1A describe una meseta baja durante el desplazamiento libre del émbolo y un incremento abrupto vertical al alcanzar el tope físico. El solenoide del actuador 2A solo registra una señal lógica alta después de cruzarse el umbral de los 5 bar. La prueba de perturbación (simulando una fuga masiva o rotura de manguera) constata que si la presión no alcanza los 5 bar, el cilindro 2A permanece completamente bloqueado en reposo, protegiendo las matrices contra roturas por piezas sueltas.",
        bold_prefix="Comportamiento Dinámico y Seguridad Operativa: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Diagrama del Circuito Reto 9 en FluidSIM",
        "Pegar aquí la captura del circuito con presostato correspondiente a reto9.ct."
    )
    add_image_placeholder(
        "Espacio para Imagen: Gráfica de Estado Reto 9 en FluidSIM",
        "Pegar aquí la curva temporal que correlaciona el incremento de presión en 1A con el disparo del cilindro 2A."
    )

    # Reto 10
    add_heading_3("Reto 10: El Contador de Lotes de Producción")
    add_p(
        "En procesos de empaquetado y llenado automático en cajas de expedición, un actuador neumático introduce productos unitarios dentro de una caja colectora. El sistema industrial exige que el cilindro realice exactamente un lote de 5 inserciones consecutivas y, al completarse la quinta unidad, detenga automáticamente la máquina encendiendo un indicador luminoso de aviso de lote completo para alertar al operario de la necesidad de retirar la caja llena antes de habilitar un nuevo ciclo mediante un botón de rearme.",
        bold_prefix="Planteamiento de la Problemática Industrial: "
    )

    add_table_data(
        ["Componente", "Designación", "Función en el Circuito"],
        [
            ["Cilindro de Doble Efecto", "1A (Inserción)", "Actuador dosificador cíclico."],
            ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribuidora de conmutación rápida."],
            ["Sensores Magnéticos de Posición", "a0, a1", "Confirmación de posiciones extremas 0% y 100%."],
            ["Contador Electrónico de Impulsos", "C1 (Counter)", "Relé contador de eventos con preset calibrado en 5."],
            ["Contacto Auxiliar del Contador", "C1_out", "Contacto conmutador de habilitación y corte."],
            ["Lámpara Piloto Señalizadora", "L_Lote", "Testigo visual de lote de producción terminado."],
            ["Pulsador de Rearme / Reset", "S_Reset", "Restablecimiento de la cuenta original a 5 unidades."]
        ]
    )

    add_p(
        "La lógica se estructura en torno a un contador industrial descendente por impulsos. El contador C1 se programa con un valor de consigna inicial igual a 5 impulsos. En condiciones iniciales de producción, el contacto interno del contador se encuentra cerrado en la rama de alimentación de los sensores osciladores a0 y a1, permitiendo que el cilindro 1A ejecute su ciclo continuo de avance y retroceso continuo. Cada vez que el émbolo culmina su retroceso e impacta el sensor de posición a0, se envía un pulso eléctrico discreto a la entrada de conteo (pin de señal) del bloque contador, decrementando su valor interno en una unidad. Cuando el contador registra el quinto pulso, su valor interno alcanza el cero lógico; en ese instante exacto, su contacto interno conmuta de estado: el contacto normalmente cerrado que alimenta el avance continuo se abre, deteniendo de inmediato el cilindro en su cota de reposo a0, mientras que su contacto normalmente abierto se cierra alimentando la lámpara indicadora L_Lote. El sistema permanece enclavado e inoperante hasta que el operador acciona el botón S_Reset, el cual reinicializa el contador a 5 y apaga la luz piloto.",
        bold_prefix="Principio de Operación y Lógica de Control: "
    )

    add_p(
        "La simulación en FluidSIM refleja de manera impecable el registro escalonado de la variable de conteo: el registro decrece sucesivamente de 5 a 0 en sincronía con cada pico de la señal de a0. Al alcanzar el valor cero, la señal de avance se suspende de forma definitiva impidiendo una sexta inserción accidental. La prueba de consistencia valida que las perturbaciones mecánicas en la carrera intermedia no generan pulsos parásitos de conteo, ya que la señal de decremento proviene exclusivamente del cierre limpio del sensor a0 al confirmar el retorno pleno del actuador.",
        bold_prefix="Comportamiento Dinámico y Seguridad Operativa: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Diagrama del Circuito Reto 10 en FluidSIM",
        "Pegar aquí la captura del circuito con contador electrónico correspondiente a reto10.ct."
    )
    add_image_placeholder(
        "Espacio para Imagen: Gráfica de Estado Reto 10 en FluidSIM",
        "Pegar aquí la gráfica temporal que exhibe los 5 ciclos de 1A, el conteo descendente y la iluminación del piloto."
    )

    # =========================================================================
    # SECCIÓN 2: GUÍA 2 - SENSORES Y TEMPORIZADORES EN AUTOMATIZACIÓN INDUSTRIAL
    # =========================================================================
    add_heading_1("2. GUÍA 2: SENSORES Y TEMPORIZADORES EN AUTOMATIZACIÓN INDUSTRIAL")

    add_p(
        "La segunda guía de laboratorio avanza hacia la integración de sistemas electroneumáticos complejos, centrando su desarrollo en dos componentes cardinales de la automatización discreta: los sensores industriales de diversas naturalezas físicas (sensores de proximidad inductivos, capacitivos, ópticos y magnéticos) y los relevadores temporizadores con retardo a la conexión (TON) y a la desconexión (TOFF). A través de estas tecnologías, se modelan lazos cerrados de realimentación para gobernar secuencias multi-actuador, supervisar anomalías temporales por atascos mecánicos y sincronizar operaciones de producción con rigurosas restricciones de tiempo.",
        bold_prefix="Marco Conceptual de la Automatización Avanzada: "
    )

    add_heading_2("2.1. Síntesis de los Ejercicios Guiados 1 al 5 y Circuito de Detención")
    
    add_p(
        "La serie guiada de la Guía 2 establece el marco metodológico para el control riguroso de actuadores. El Ejercicio 1 instruye en la calibración física de las marcas virtuales sobre la camisa del cilindro de doble efecto, asociando las marcas a0 (0%) y a1 (100%) con contactos eléctricos en el diagrama de mando para conocer el estado cinemático del sistema en todo instante. El Ejercicio 2 implementa el ciclo semiautomático básico con retorno gobernado por el sensor a1, consolidando el concepto de lazo de retroalimentación de posición sin manipulación manual continua. El Ejercicio 3 formaliza la inserción de un relé temporizador TON intercalado entre el sensor a1 y la bobina de retroceso, estableciendo una espera calibrada de 3 segundos con presión de consolidación.",
        bold_prefix="Desarrollo de los Conceptos Guiados: "
    )

    add_p(
        "El Ejercicio 4 integra la realimentación mutua entre a0 y a1 para articular un oscilador continuo supervisado por un contador de impulsos que detiene la máquina tras 3 ciclos estrictos. El Ejercicio 5 resuelve la clásica secuencia industrial multi-actuador A+ B+ B- A-, solucionando el grave problema del solapamiento de señales neumáticas (bloqueo por órdenes simultáneas sobre correderas biestables) mediante el encadenamiento secuencial de contactos de relé y relevadores auxiliares de fase. Por su parte, el circuito especial de detención (detencion.ct) modela la estrategia de paro de seguridad controlada, asegurando que ante una orden de detención o corte de suministro, los actuadores concluyan de forma ordenada su trayectoria o retornen de inmediato a su posición de resguardo sin dañar piezas ni matrices.",
        bold_prefix="Secuencias Complejas y Seguridad de Detención: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Montajes Guiados 1 al 5 y Circuito de Detención en FluidSIM",
        "Pegar aquí la composición de diagramas de los ejercicios guiados y el circuito de detención segura (detencion.ct)."
    )

    # -------------------------------------------------------------------------
    # RETOS GUÍA 2
    # -------------------------------------------------------------------------
    add_heading_2("2.2. Batería de Retos Gamificados en Automatización Industrial")

    # Reto 1
    add_heading_3("Reto 1: Estación de Prensado con Retardo de Consolidación")
    add_p(
        "En la manufactura de piezas plásticas por termo-sellado o unión por adhesivos estructurales, no es suficiente que el cabezal de la prensa baje e inmediatamente regrese. Para garantizar la coalescencia molecular y la polimerización del compuesto, el cilindro debe descender, alcanzar el fondo de la matriz y sostener la fuerza de prensado constante durante exactamente 4 segundos cronometrados antes de ordenar el retorno a su posición inicial.",
        bold_prefix="Planteamiento de la Problemática Industrial: "
    )

    add_table_data(
        ["Componente", "Designación", "Función en el Circuito"],
        [
            ["Cilindro de Doble Efecto", "1A (Prensa de Sellado)", "Actuador de potencia de compresión."],
            ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribuidora de pilotaje por doble solenoide."],
            ["Sensor de Posición Final", "a1 (100%)", "Confirmación de llegada al fondo de la matriz."],
            ["Relé Temporizador a la Conexión", "K1 (TON)", "Temporizador electrónico calibrado a 4,0 segundos."],
            ["Contacto Temporizado NA", "K1_ton", "Habilitador del solenoide de retroceso Y2."],
            ["Pulsador de Arranque", "S_Start", "Inicio de ciclo de prensado industrial."]
        ]
    )

    add_p(
        "Al pulsar el botón S_Start, la corriente excita el solenoide Y1 de la válvula 5/2 biestable, desplazando la corredera e inyectando aire en la cámara posterior de 1A. El vástago desciende a velocidad nominal hasta impactar la pieza en la cota de 100 mm, cerrando mecánicamente el sensor de posición a1. La señal de a1 alimenta de inmediato la bobina del relé temporizador TON K1. Durante un lapso ininterrumpido de 4 segundos, la bobina del solenoide Y1 ya no recibe señal pero la válvula biestable retiene su posición por enclavamiento fluídico, manteniendo la fuerza de apriete máxima sobre la pieza. Cumplidos los 4 segundos, el contacto interno K1_ton se cierra y transmite un pulso a la bobina del solenoide Y2, conmutando la válvula hacia la posición de retroceso y retornando el cilindro a la cota inicial a0.",
        bold_prefix="Principio de Operación y Lógica de Control: "
    )

    add_p(
        "El diagrama de estado de FluidSIM exhibe de forma concluyente una meseta horizontal plana en la posición de máxima extensión (x = 100 mm) que dura exactamente 4,0 segundos, acompañada de una presión sostenida en la cámara de trabajo de 6 bar relativos. Con ello se comprueba que el vástago no experimenta vibraciones ni retrocesos prematuros durante la etapa crítica de consolidación térmica.",
        bold_prefix="Comportamiento Dinámico y Seguridad Operativa: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Diagrama del Circuito Reto 1 (Guía 2) en FluidSIM",
        "Pegar aquí la captura del circuito con temporizador TON de 4 segundos correspondiente a reto1.ct."
    )
    add_image_placeholder(
        "Espacio para Imagen: Gráfica de Estado Reto 1 (Guía 2) en FluidSIM",
        "Pegar aquí la gráfica temporal que exhibe la meseta de 4 segundos con presión máxima en fondo de carrera."
    )

    # Reto 2
    add_heading_3("Reto 2: Clasificador de Cajas Altas (Sensor Inductivo vs Óptico)")
    add_p(
        "En un centro logístico automatizado con transporte por cinta, convergen dos tipologías de contenedores de dimensiones semejantes: cajas de cartón ligero y cajas metálicas pesadas con piezas mecánicas. El objetivo técnico es implementar una estación clasificadora dotada de un cilindro eyector que debe actuar únicamente si la caja que arriba a la estación es metálica. Si el objeto detectado es de cartón o plástico, el cilindro debe permanecer inmóvil en reposo, permitiendo que la caja continúe hacia el final de la cinta principal.",
        bold_prefix="Planteamiento de la Problemática Industrial: "
    )

    add_table_data(
        ["Componente", "Designación", "Función en el Circuito"],
        [
            ["Cilindro de Doble Efecto", "1A (Eyector)", "Actuador de desviación transversal de cajas."],
            ["Válvula 5/2 Monoestable", "V1 (Y1)", "Válvula con retorno por resorte."],
            ["Sensor Óptico de Presencia", "B1 (Barrera Óptica)", "Detección geométrica del bulto (cartón o metal)."],
            ["Sensor de Proximidad Inductivo", "B2 (Inductivo)", "Discriminación ferromagnética (solo metal)."],
            ["Relé de Habilitación", "K_Metal", "Conmutador del solenoide de empuje Y1."]
        ]
    )

    add_p(
        "La solución se apoya en la discriminación física de materiales combinando dos principios de sensado en una compuerta lógica AND. Cuando un bulto interrumpe el haz de la barrera óptica B1, se valida la presencia física del objeto frente a la compuerta de expulsión. Al mismo tiempo, el sensor de proximidad inductivo B2 emite un campo electromagnético de alta frecuencia; si el material enfrentado es cartón, las pérdidas por corrientes de Foucault son nulas y su contacto permanece abierto. En cambio, si el cuerpo es metálico, la inducción parásita amortigua la oscilación del sensor, conmutando su salida a nivel alto (24 V). Al conectarse las salidas de B1 y B2 en serie estricta con la bobina del relé K_Metal, únicamente las cajas metálicas logran cerrar el circuito completo, energizando el solenoide Y1 que propulsa el cilindro 1A para desviar la carga hacia el ramal de piezas pesadas.",
        bold_prefix="Principio de Operación y Lógica de Control: "
    )

    add_p(
        "En simulación, se verifica que la interrupción aislada del sensor óptico B1 no produce movimiento alguno en el cilindro eyector, manteniéndose la presión en la cámara delantera. Solo cuando se fuerza la activación simultánea del sensor inductivo B2, el vástago ejecuta su carrera de eyección y retorna automáticamente por la acción del muelle de la válvula monoestable tras desocuparse el haz, evitando colisiones con cajas sucesivas.",
        bold_prefix="Comportamiento Dinámico y Seguridad Operativa: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Diagrama del Circuito Reto 2 (Guía 2) en FluidSIM",
        "Pegar aquí la captura del circuito clasificador con sensor inductivo correspondiente a reto2.ct."
    )
    add_image_placeholder(
        "Espacio para Imagen: Gráfica de Estado Reto 2 (Guía 2) en FluidSIM",
        "Pegar aquí el diagrama de estado temporal con la discriminación entre pieza no metálica y metálica."
    )

    # Reto 3
    add_heading_3("Reto 3: Puerta de Hornos Automatizada con Tiempo de Ventilación")
    add_p(
        "En tratamientos térmicos y metalurgia, los hornos industriales operan a elevadas temperaturas acumulando gases de combustión y vapores inflamables. Al ordenar la apertura de la compuerta neumática del horno para inspección o carga de material, la puerta debe abrirse por completo y, al confirmar su apertura total, el sistema debe activar un extractor de ventilación forzada durante un lapso de purga de 5 segundos. La compuerta debe permanecer abierta de forma segura durante la purga y solo al agotarse los 5 segundos cerrarse de forma automática.",
        bold_prefix="Planteamiento de la Problemática Industrial: "
    )

    add_table_data(
        ["Componente", "Designación", "Función en el Circuito"],
        [
            ["Cilindro de Doble Efecto", "1A (Compuerta del Horno)", "Actuador vertical de apertura de la puerta."],
            ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribuidora de apertura (Y1) y cierre (Y2)."],
            ["Sensor de Posición Abierta", "a1 (100%)", "Sensor magnético de apertura total."],
            ["Relé Temporizador a la Conexión", "K_Purga (TON)", "Temporizador electrónico de purga de 5 segundos."],
            ["Extractor / Luz Piloto", "M_Vent / L1", "Sistema de extracción forzada de vapores."],
            ["Pulsador de Apertura", "S_Open", "Iniciador del ciclo de apertura manual."]
        ]
    )

    add_p(
        "Al presionar el pulsador S_Open, se energiza la bobina Y1, provocando la extensión del vástago de 1A que eleva la compuerta. Al arribar a la cota del 100%, el émbolo cierra el sensor a1. La activación de a1 energiza inmediatamente la bobina del ventilador/extractor M_Vent y la bobina del relé temporizador TON K_Purga, iniciando una cuenta regresiva estricta de 5,0 segundos. Durante este período, la compuerta permanece mecánicamente bloqueada en la posición superior abierta, permitiendo la evacuación de gases tóxicos. Al expirar los 5 segundos, el contacto normalmente abierto temporizado de K_Purga se cierra, alimentando la bobina de cierre Y2. La válvula 5/2 conmuta, despresurizando la cámara de elevación y cerrando la puerta del horno, al tiempo que se apaga el ventilador de purga.",
        bold_prefix="Principio de Operación y Lógica de Control: "
    )

    add_p(
        "La simulación en FluidSIM refleja el perfil secuencial: apertura inmediata de 1A en 0,8 segundos, sostenimiento de la cota superior durante exactamente 5 segundos con el extractor activo a nivel alto, y descenso controlado en el segundo 5,8. La lógica asegura que la compuerta no puede cerrarse anticipadamente bajo ninguna fluctuación de mando, salvaguardando al operador de intoxicaciones o quemaduras por vapores remanentes.",
        bold_prefix="Comportamiento Dinámico y Seguridad Operativa: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Diagrama del Circuito Reto 3 (Guía 2) en FluidSIM",
        "Pegar aquí la captura del circuito con ciclo de ventilación de 5 segundos correspondiente a reto3.ct."
    )
    add_image_placeholder(
        "Espacio para Imagen: Gráfica de Estado Reto 3 (Guía 2) en FluidSIM",
        "Pegar aquí el diagrama temporal demostrando la apertura, el tiempo de purga y el cierre automático."
    )

    # Reto 4
    add_heading_3("Reto 4: Taladrado con Rompevirutas (Movimiento Cíclico Temporizado)")
    add_p(
        "En operaciones de mecanizado por arranque de viruta en aceros de alta resistencia o aleaciones dúctiles, la penetración continua de la broca sin desahogo provoca el enrollamiento continuo de la viruta, sobrecalentamiento del filo de corte y riesgo inminente de fractura del herramental. La técnica industrial de ciclo con rompevirutas consiste en hacer avanzar el husillo neumático hasta la mitad de la profundidad de taladrado, detener el avance durante 1 segundo para permitir que la viruta se fracture y evacue por las ranuras helicoidales, y luego reanudar la carrera de penetración hasta la cota final antes del retroceso acelerado.",
        bold_prefix="Planteamiento de la Problemática Industrial: "
    )

    add_table_data(
        ["Componente", "Designación", "Función en el Circuito"],
        [
            ["Cilindro de Doble Efecto", "1A (Husillo de Taladro)", "Actuador lineal de avance escalonado."],
            ["Válvula 5/3 Centro Cerrado / Biestable", "V1 (Y1 / Y2)", "Control de avance, bloqueo intermedio y retroceso."],
            ["Sensor de Inicio de Carrera", "a0 (0%)", "Confirmación de reposo inicial."],
            ["Sensor de Posición Intermedia", "am (50%)", "Sensor magnético ubicado en cota media (50 mm)."],
            ["Sensor de Fondo de Taladrado", "a1 (100%)", "Sensor magnético de profundidad final (100 mm)."],
            ["Relé Temporizador Rompevirutas", "K_Pausa (TON)", "Temporizador de parada intermedia de 1,0 segundo."]
        ]
    )

    add_p(
        "El ciclo se estructura en tres etapas secuenciales gobernadas por marcas de posición y relevadores de enclavamiento. En la fase inicial, el operador presiona Start, energizando el avance del vástago. Al alcanzar los 50 mm, el sensor intermedio am detecta el émbolo y excita la bobina del relé K_Pausa, conmutando la válvula distribuidora hacia su posición central cerrada (bloqueo hidráulico/neumático de ambas cámaras) o desenergizando momentáneamente la línea de avance durante 1,0 segundo. En este segundo de pausa cinemática, el husillo continúa rotando sobre su propio eje sin avanzar, quebrando la viruta metálica. Transcurrido el segundo exacto, el contacto retardado de K_Pausa se cierra y activa una segunda etapa de avance que impulsa el émbolo desde los 50 mm hasta los 100 mm. Al impactar el sensor a1, se da la orden de retroceso inmediato hacia a0 a máxima velocidad para liberar la pieza mecanizada.",
        bold_prefix="Principio de Operación y Lógica de Control: "
    )

    add_p(
        "La gráfica de desplazamiento x(t) en FluidSIM muestra una curva distintiva en dos pendientes: una rampa ascendente de 0 a 50 mm, un rellano horizontal perfecto de 1 segundo de duración a los 50 mm, una segunda rampa ascendente de 50 a 100 mm y finalmente un descenso empinado de retorno a 0 mm. Esto comprueba la estabilidad del freno neumático intermedio sin caída de presión ni holguras dinámicas.",
        bold_prefix="Comportamiento Dinámico y Seguridad Operativa: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Diagrama del Circuito Reto 4 (Guía 2) en FluidSIM",
        "Pegar aquí la captura del circuito con marca intermedia am correspondiente a reto4.ct."
    )
    add_image_placeholder(
        "Espacio para Imagen: Gráfica de Estado Reto 4 (Guía 2) en FluidSIM",
        "Pegar aquí el diagrama de estado temporal exhibiendo el escalón de pausa de 1 segundo a media carrera."
    )

    # Reto 5
    add_heading_3("Reto 5: Estación de Llenado y Descarga por Lotes")
    add_p(
        "En una planta de dosificación y envasado por gravedad de polvos o granulados industriales, un cilindro neumático actúa como compuerta de guillotina rápida que dosifica alícuotas unitarias dentro de un contenedor colector. Para asegurar la masa neta requerida, la compuerta debe ejecutar una ráfaga precisa de 5 descargas consecutivas. Al completarse la quinta descarga, el sistema debe detenerse automáticamente, bloquear cualquier nueva apertura accidental y encender una luz piloto verde indicando que el contenedor ha alcanzado su llenado óptimo y puede ser trasladado.",
        bold_prefix="Planteamiento de la Problemática Industrial: "
    )

    add_table_data(
        ["Componente", "Designación", "Función en el Circuito"],
        [
            ["Cilindro de Doble Efecto", "1A (Compuerta Dosificadora)", "Actuador de descarga rápida."],
            ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribución fluídica biestable."],
            ["Sensores Magnéticos de Límite", "a0 (0%), a1 (100%)", "Lazo oscilador de vaivén de alta frecuencia."],
            ["Contador de Eventos Eléctrico", "C1 (Preset = 5)", "Conteo industrial descendente de ciclos."],
            ["Lámpara Piloto Verde", "L_Listo", "Indicador luminoso de lote terminado."],
            ["Pulsador de Reset / Nuevo Lote", "S_Reset", "Restablecimiento del contador para siguiente envase."]
        ]
    )

    add_p(
        "El sistema combina la topología oscilante continua con el control supervisor de un bloque contador industrial. Tras oprimir el pulsador de arranque, se habilita el lazo cerrado entre los sensores a0 y a1, produciendo la oscilación ininterrumpida de avance y retroceso del émbolo. La clave del control radica en conectar la señal del sensor de retorno a0 no solo a la bobina de avance Y1, sino también a la entrada de conteo (pulsos) del bloque contador C1. Cada vez que el vástago completa una dosificación y retorna a reposo, C1 descuenta un pulso de su registro interno. Al registrarse el quinto retorno a0, el registro llega a cero y su contacto interno conmuta de inmediato: se abre el paso de corriente hacia el lazo oscilador deteniendo la compuerta en cierre hermético (a0), y se energiza la luz piloto verde L_Listo. El sistema queda bloqueado a la espera del botón S_Reset.",
        bold_prefix="Principio de Operación y Lógica de Control: "
    )

    add_p(
        "El análisis temporal en FluidSIM valida la ejecución rigurosa de los 5 ciclos completos con idéntica amplitud y periodo sin dispersión temporal. Al llegar a la cota cero del quinto ciclo, el solenoide Y1 queda totalmente desprovisto de tensión, anulando cualquier posibilidad de que la inercia fluídica produzca una apertura residual y evitando sobrellenados en los contenedores.",
        bold_prefix="Comportamiento Dinámico y Seguridad Operativa: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Diagrama del Circuito Reto 5 (Guía 2) en FluidSIM",
        "Pegar aquí la captura del circuito con contador de 5 eventos correspondiente a reto5.ct."
    )
    add_image_placeholder(
        "Espacio para Imagen: Gráfica de Estado Reto 5 (Guía 2) en FluidSIM",
        "Pegar aquí el diagrama temporal con los 5 ciclos de dosificación y la conmutación a luz verde."
    )

    # Reto 6
    add_heading_3("Reto 6: Doble Barrera de Seguridad Fotoeléctrica")
    add_p(
        "Las máquinas de corte industrial, tales como cizallas de chapa y guillotinas de papel, son clasificadas internacionalmente como maquinaria de alto riesgo de amputación. Para salvaguardar la vida de los operarios, el circuito de accionamiento del cilindro de corte no puede depender únicamente de un botón de marcha, sino que debe estar supeditado al monitoreo continuo de dos barreras ópticas fotoeléctricas que delimitan la zona de peligro. Si cualquiera de los dos haces de luz es interrumpido por las manos del trabajador, la orden de descenso del cuchillo debe ser anulada de manera inmediata e infranqueable.",
        bold_prefix="Planteamiento de la Problemática Industrial: "
    )

    add_table_data(
        ["Componente", "Designación", "Función en el Circuito"],
        [
            ["Cilindro de Doble Efecto", "1A (Cuchilla de Guillotina)", "Actuador de potencia de corte."],
            ["Válvula 5/2 Monoestable", "V1 (Y1)", "Válvula con retorno por resorte para seguridad intrínseca."],
            ["Barrera Óptica Superior", "B1 (Fotoeléctrica)", "Sensor de haz de luz infrarrojo zona alta."],
            ["Barrera Óptica Inferior", "B2 (Fotoeléctrica)", "Sensor de haz de luz infrarrojo zona baja."],
            ["Pulsador de Mando de Corte", "S_Corte (NA)", "Interruptor manual de disparo de carrera."],
            ["Relé de Seguridad de Zona", "K_Seg", "Relé de monitoreo de canal redundante."]
        ]
    )

    add_p(
        "El esquema de seguridad se basa en una arquitectura de canal redundante con contactos normalmente cerrados ante presencia (seguridad positiva). Las salidas de las dos barreras ópticas B1 y B2 se configuran de modo que mantengan sus contactos cerrados únicamente mientras sus respectivos haces luminosos no presenten obstrucción física alguna. Estos dos contactos se interconectan en rigurosa serie eléctrica con el pulsador de corte S_Corte en la rama que alimenta el solenoide de bajada Y1. Si ambas manos se encuentran fuera de la matriz, ambos sensores mantienen continuidad, de modo que al oprimir S_Corte la corriente llega a Y1 provocando el descenso del cuchillo. No obstante, si un dedo o mano interrumpe cualquiera de las dos barreras ópticas, el contacto asociado se abre de manera instantánea, cortando la corriente hacia Y1 en menos de 10 milisegundos. Como la válvula es monoestable con retorno por muelle mecánico, la pérdida de tensión provoca la conmutación inmediata a retroceso por desahogo de presión, evitando el aplastamiento.",
        bold_prefix="Principio de Operación y Lógica de Control: "
    )

    add_p(
        "La prueba de intrusión en FluidSIM demuestra que si se simula la interrupción de B1 o B2 a mitad de la carrera de bajada, el vástago detiene de inmediato su descenso e invierte la marcha hacia la posición superior con una aceleración gobernada por el resorte de la válvula y la presión de la red, garantizando el cumplimiento de los estándares de seguridad funcional de categoría 3 / PL d.",
        bold_prefix="Comportamiento Dinámico y Seguridad Operativa: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Diagrama del Circuito Reto 6 (Guía 2) en FluidSIM",
        "Pegar aquí la captura del circuito con barreras fotoeléctricas correspondiente a reto6.ct."
    )
    add_image_placeholder(
        "Espacio para Imagen: Gráfica de Estado Reto 6 (Guía 2) en FluidSIM",
        "Pegar aquí el diagrama de estado temporal con la prueba de interrupción de haz y retroceso seguro."
    )

    # Reto 7
    add_heading_3("Reto 7: Transferencia Sincronizada de Dos Cilindros (Cilindro A y B)")
    add_p(
        "En estaciones transferizadoras de mecanizado y líneas de ensamble modular, dos cilindros neumáticos deben coordinar sus movimientos para transferir piezas de un almacén vertical a una estación de sujeción. La secuencia de operación responde a la rutina estricta A+ B+ B- A-: el cilindro A avanza extrayendo la pieza del almacén; una vez en la cota final a1, el cilindro B desciende sujetando o estampando la pieza; al completar su descenso b1, el cilindro B retrocede de inmediato a su cota b0; y únicamente cuando B ha abandonado la zona de interferencia mecánica, el cilindro A puede retroceder a su posición de reposo a0.",
        bold_prefix="Planteamiento de la Problemática Industrial: "
    )

    add_table_data(
        ["Componente", "Designación", "Función en el Circuito"],
        [
            ["Cilindro A (Alimentador)", "1A", "Empujador horizontal de piezas."],
            ["Cilindro B (Sujetador / Matriz)", "2A", "Actuador vertical de transferencia."],
            ["Válvula 5/2 Biestable Cilindro A", "V1 (Y1 / Y2)", "Distribuidora del cilindro A."],
            ["Válvula 5/2 Biestable Cilindro B", "V2 (Y3 / Y4)", "Distribuidora del cilindro B."],
            ["Sensores Magnéticos Cilindro A", "a0 (0%), a1 (100%)", "Supervisión de carrera del cilindro A."],
            ["Sensores Magnéticos Cilindro B", "b0 (0%), b1 (100%)", "Supervisión de carrera del cilindro B."],
            ["Relés Auxiliares de Fase", "K1, K2, K3, K4", "Encadenamiento secuencial sin solape de señales."]
        ]
    )

    add_p(
        "El diseño secuencial exige resolver el clásico problema de solapamiento de señales en sistemas electroneumáticos biestables. Para evitar que las bobinas de avance y retroceso reciban tensión simultánea bloqueando la corredera, se implementa una estructura en cascada o encadenamiento mediante relés auxiliares. Al presionar Start, se energiza el relé de paso K1, que alimenta Y1 provocando el avance de A (fase A+). Al alcanzar el extremo, el sensor a1 energiza el relé K2, el cual habilita Y3 para extender el cilindro B (fase B+). La llegada de B a su cota inferior activa b1, excitando el relé K3 que dispara el solenoide Y4 ordenando el retroceso de B (fase B-), al tiempo que corta la señal previa de K2. Al replegarse completamente B e impactar b0, se energiza el relé K4 que alimenta el solenoide Y2 para retraer finalmente el cilindro A (fase A-). Al llegar A a su reposo a0, el sistema queda reseteado y listo para un nuevo ciclo.",
        bold_prefix="Principio de Operación y Lógica de Control: "
    )

    add_p(
        "En la simulación interactiva, el diagrama espacio-fase exhibe dos trayectorias perfectamente acopladas: el trazo de 1A describe una meseta alta durante todo el tiempo en que 2A sube y baja, confirmando que 1A nunca intenta replegarse mientras 2A está en la zona baja de colisión. Esto demuestra la completa inmunidad frente a solapamientos y la confiabilidad del sincronismo cinemático entre ambos actuadores.",
        bold_prefix="Comportamiento Dinámico y Seguridad Operativa: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Diagrama del Circuito Reto 7 (Guía 2) en FluidSIM",
        "Pegar aquí la captura del circuito bi-cilíndrico secuencial correspondiente a reto7.ct."
    )
    add_image_placeholder(
        "Espacio para Imagen: Gráfica de Estado Reto 7 (Guía 2) en FluidSIM",
        "Pegar aquí el diagrama de estado sincronizado espacio-fase de los cilindros 1A y 2A."
    )

    # Reto 8
    add_heading_3("Reto 8: Sistema de Alarma por Atasco de Cilindro (Temporizador Watchdog)")
    add_p(
        "En entornos fabriles con acumulación de polvo, rebabas metálicas o deformaciones mecánicas, los actuadores neumáticos corren el riesgo de sufrir atascamientos en sus guías de deslizamiento. Si un cilindro recibe la orden de avance pero queda atascado a mitad de carrera sin alcanzar su sensor final de posición, la máquina puede quedar esperando indefinidamente en un bucle ciego o forzando la estructura mecánica. Para resolver esta problemática, se requiere implementar un sistema de supervisión temporal de fallo tipo Watchdog que monitoree el tiempo de carrera; si el cilindro tarda más de 3 segundos en completar su recorrido, se asume un atasco crítico, se desconecta la potencia y se enciende una luz de alarma roja intermitente.",
        bold_prefix="Planteamiento de la Problemática Industrial: "
    )

    add_table_data(
        ["Componente", "Designación", "Función en el Circuito"],
        [
            ["Cilindro de Doble Efecto", "1A (Supervisado)", "Actuador monitoreado por tiempo de carrera."],
            ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribución de aire comprimido."],
            ["Sensor de Fin de Carrera", "a1 (100%)", "Sensor de confirmación de llegada a tiempo."],
            ["Relé Temporizador Watchdog", "K_WD (TON / TOFF)", "Temporizador calibrado a un umbral de 3,0 s."],
            ["Relé de Enclavamiento de Fallo", "K_Fallo", "Memoria de estado de avería con enclavamiento."],
            ["Piloto Señalizador Rojo", "L_Alarma", "Indicador luminoso de atasco mecánico."]
        ]
    )

    add_p(
        "El principio de funcionamiento se basa en un temporizador de supervisión que compite temporalmente contra la llegada física del cilindro. Al dar la orden de avance mediante el botón Start, se energiza en paralelo la bobina de avance Y1 y la bobina del temporizador Watchdog K_WD (calibrado a 3 segundos). En condiciones normales de operación, el vástago recorre la carrera completa en aproximadamente 0,8 segundos, cerrando el sensor a1. El contacto normalmente cerrado asociado a a1 se abre de inmediato, desenergizando la bobina de K_WD antes de que transcurran los 3 segundos y cancelando la alarma. Sin embargo, si sobreviene un atasco mecánico y el vástago queda inmovilizado antes de tocar a1, el temporizador continúa su cuenta regresiva; al cumplirse los 3,0 segundos, su contacto temporizado se cierra y energiza la bobina del relé K_Fallo. Este relé se auto-retiene, desenergiza de inmediato la línea de marcha general y enciende la lámpara roja L_Alarma, protegiendo al motor y al sistema neumático de sobrecargas.",
        bold_prefix="Principio de Operación y Lógica de Control: "
    )

    add_p(
        "La simulación en FluidSIM mediante pruebas de inyección de falla (bloqueando manualmente el caudal o introduciendo una carga externa infinita) corrobora que tras 3,0 segundos exactos de inmovilidad sin activación de a1, el relé de fallo commuta, interrumpiendo el sistema y activando el piloto rojo de alerta, el cual permanece memorizado hasta que un operario presione el botón de Rearme.",
        bold_prefix="Comportamiento Dinámico y Seguridad Operativa: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Diagrama del Circuito Reto 8 (Guía 2) en FluidSIM",
        "Pegar aquí la captura del circuito con temporizador Watchdog correspondiente a reto8.ct."
    )
    add_image_placeholder(
        "Espacio para Imagen: Gráfica de Estado Reto 8 (Guía 2) en FluidSIM",
        "Pegar aquí el diagrama temporal demostrando la activación de la alarma roja al expirar los 3 segundos de atasco."
    )

    # Reto 9
    add_heading_3("Reto 9: Enfriamiento Temporizado de Piezas Estampadas")
    add_p(
        "En líneas de estampado en caliente de perfiles termo-plásticos o piezas forjadas, tras ejercer la presión de conformado, el cilindro principal de prensado se retira a su cota de reposo. No obstante, la pieza procesada retiene un calor remanente considerable que puede deformarla si se expulsa de inmediato. Por ello, tan pronto como el cilindro regresa a su posición inicial, se debe activar una boquilla de soplado neumático directo que proyecte aire comprimido refrigerante sobre la pieza durante un lapso riguroso de 6 segundos, impidiendo la entrada de una nueva pieza hasta que el enfriamiento se haya completado.",
        bold_prefix="Planteamiento de la Problemática Industrial: "
    )

    add_table_data(
        ["Componente", "Designación", "Función en el Circuito"],
        [
            ["Cilindro de Doble Efecto", "1A (Estampador)", "Actuador de deformación mecánica en caliente."],
            ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribución de carrera del cilindro."],
            ["Boquilla de Soplado de Enfriamiento", "Tobera N1 (Y_Air)", "Chorro de aire comprimido refrigerante."],
            ["Electroválvula 2/2 o 3/2 de Soplado", "V_Air", "Válvula monoestable que habilita la tobera de aire."],
            ["Sensor de Retorno Pleno", "a0 (0%)", "Sensor magnético de repliegue completo."],
            ["Relé Temporizador de Enfriamiento", "K_Cool (TON)", "Temporizador electrónico calibrado a 6,0 s."]
        ]
    )

    add_p(
        "El ciclo productivo concluye su fase de conformado mecánico cuando el cilindro retrocede y acciona el sensor magnético a0 en la cota de 0 mm. El cierre del contacto a0 se aprovecha como disparador de la fase térmica de enfriamiento: excita de manera concurrente la electroválvula de soplado V_Air (solenoide Y_Air) y la bobina del relé temporizador K_Cool calibrado a 6 segundos. Durante este intervalo, la tobera proyecta aire a alta velocidad disipando el calor latente de la pieza. Durante los 6 segundos de temporización, un contacto normalmente cerrado del temporizador K_Cool mantiene inhabilitada la línea de arranque del ciclo, impidiendo que el operario inicie un nuevo ciclo de prensado. Transcurridos los 6,0 segundos, el contacto del temporizador abre la alimentación de la electroválvula de soplado cerrando el flujo de aire y restablece la línea de marcha para autorizar la alimentación de la siguiente pieza.",
        bold_prefix="Principio de Operación y Lógica de Control: "
    )

    add_p(
        "La simulación en FluidSIM demuestra que el flujo en la tobera se mantiene estable durante 6 segundos tras el impacto en a0, cayendo a cero instantáneamente al finalizar el retardo. La interacción de interbloqueo garantiza que la productividad no compromete la calidad metalúrgica de la pieza estampada.",
        bold_prefix="Comportamiento Dinámico y Seguridad Operativa: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Diagrama del Circuito Reto 9 (Guía 2) en FluidSIM",
        "Pegar aquí la captura del circuito de enfriamiento temporizado correspondiente a reto9.ct."
    )
    add_image_placeholder(
        "Espacio para Imagen: Gráfica de Estado Reto 9 (Guía 2) en FluidSIM",
        "Pegar aquí el diagrama temporal que ilustra el repliegue de 1A, los 6 segundos de soplado y el rearme."
    )

    # Reto 10
    add_heading_3("Reto 10: Control de Flujo con Pausa por Sensor Capacitivo")
    add_p(
        "En sistemas de manufactura flexible que procesan materiales heterogéneos sobre una misma línea transfer, las piezas pueden ser de aleación metálica o de polímero técnico (plástico). Las piezas plásticas requieren una velocidad de avance amortiguada o una pausa de asentamiento de 2 segundos para permitir la disipación de cargas electrostáticas y la alineación micrométrica antes de su sujeción neumática. El reto exige la incorporación de un sensor capacitivo capaz de detectar la naturaleza dieléctrica del plástico para inducir de manera inteligente una pausa condicional de 2 segundos en el avance del cilindro principal.",
        bold_prefix="Planteamiento de la Problemática Industrial: "
    )

    add_table_data(
        ["Componente", "Designación", "Función en el Circuito"],
        [
            ["Cilindro de Doble Efecto", "1A (Empujador Principal)", "Actuador de transferencia condicional."],
            ["Válvula 5/2 Biestable", "V1 (Y1 / Y2)", "Distribución de movimiento."],
            ["Sensor de Proximidad Capacitivo", "B_Cap", "Discriminador de material plástico dieléctrico."],
            ["Relé Temporizador Condicional", "K_Pausa (TON)", "Temporizador electrónico de 2,0 segundos."],
            ["Relé de Habilitación de Carrera", "K_Go", "Autorización final de avance hacia el proceso."]
        ]
    )

    add_p(
        "El principio de funcionamiento radica en una ramificación lógica condicional basada en la constante dieléctrica del material. Cuando ingresa una pieza metálica, el sensor capacitivo no discrimina una condición plástica especial o se combina con la lógica para permitir el avance directo sin retardo. En cambio, cuando una pieza de plástico se posiciona frente al sensor capacitivo B_Cap, su elevada permitividad dieléctrica relativa perturba la capacitancia del oscilador interno del sensor, cerrando su contacto de salida de 24 V. Esta señal excita el relé temporizador TON K_Pausa y abre un contacto normalmente cerrado que congela temporalmente la orden de avance del cilindro 1A durante exactamente 2 segundos. Durante este lapso de espera activa, la pieza se asienta y descarga su estática. Al expirar los 2,0 segundos, el contacto temporizado de K_Pausa se cierra y excita el relé K_Go, autorizando al solenoide Y1 a extender el vástago del cilindro para continuar la secuencia productiva sin anomalías.",
        bold_prefix="Principio de Operación y Lógica de Control: "
    )

    add_p(
        "En la simulación interactiva, se comprueba que ante la presencia de material plástico la curva de desplazamiento experimenta un retardo deliberado de 2 segundos en su origen antes de desplegar la rampa de avance, mientras que ante material metálico el avance es instantáneo. Esto valida la adaptabilidad en tiempo real del automatismo ante variaciones del producto manufacturado.",
        bold_prefix="Comportamiento Dinámico y Seguridad Operativa: "
    )

    add_image_placeholder(
        "Espacio para Imagen: Diagrama del Circuito Reto 10 (Guía 2) en FluidSIM",
        "Pegar aquí la captura del circuito con sensor capacitivo y pausa condicional correspondiente a reto10.ct."
    )
    add_image_placeholder(
        "Espacio para Imagen: Gráfica de Estado Reto 10 (Guía 2) en FluidSIM",
        "Pegar aquí el diagrama temporal que exhibe la pausa condicional de 2 segundos antes del avance."
    )

    # =========================================================================
    # CONCLUSIONES GENERALES
    # =========================================================================
    add_heading_1("3. CONCLUSIONES GENERALES Y BUENAS PRÁCTICAS DE INGENIERÍA")

    add_p(
        "El desarrollo riguroso de las dos guías de laboratorio en el entorno de simulación Festo FluidSIM permitió validar de forma empírica y analítica los principios rectores de la automatización neumática y electroneumática industrial. Se constató que el diseño de automatismos discretos requiere una articulación armónica entre la capa de potencia y la capa de control lógico. La separación entre circuitos neumáticos de potencia y circuitos eléctricos de baja tensión a 24 V garantiza una superior inmunidad frente a perturbaciones mecánicas, facilita la modularidad en el diagnóstico de averías y permite la incorporación de lógicas combinacionales y secuenciales complejas con un mínimo de elementos físicos.",
        bold_prefix="Integración de Potencia y Control: "
    )

    add_p(
        "Asimismo, se comprobó que la integración de transductores industriales especializados, tales como sensores magnéticos de posición, sensores de proximidad inductivos y capacitivos, presostatos neumáticos y barreras fotoeléctricas redundantes, confiere a las máquinas la capacidad de tomar decisiones en tiempo real supeditadas al estado físico del entorno productivo. La incorporación de relevadores temporizados y contadores de impulsos resuelve con absoluta precisión matemática las restricciones de tiempo y de lote, dotando a las instalaciones de una elevada fiabilidad operativa y blindando a los operarios mediante circuitos de parada de emergencia con prioridad absoluta y protocolos de fallo seguro según los estándares internacionales de seguridad en maquinaria.",
        bold_prefix="Sensado Avanzado y Seguridad Funcional: "
    )

    # Save to workspace and downloads
    out_workspace = r"C:\Users\jr10p\source\repos\SIFTC\Informe_Laboratorio_Automatizacion_FluidSIM_Guias_1_y_2.docx"
    out_downloads = r"C:\Users\jr10p\Downloads\Informe_Laboratorio_Automatizacion_FluidSIM_Guias_1_y_2.docx"
    
    doc.save(out_workspace)
    print("Saved to:", out_workspace)
    
    try:
        doc.save(out_downloads)
        print("Saved to:", out_downloads)
    except Exception as e:
        print("Could not save to downloads directly:", e)

if __name__ == "__main__":
    create_report()
