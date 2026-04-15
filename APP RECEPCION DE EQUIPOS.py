import tkinter as tk
import tkinter.messagebox as messagebox
import os
import sys

# Intentar importar reportlab; si falta, avisar al usuario al guardar
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib import colors
    from reportlab.lib.units import cm
    REPORTLAB_AVAILABLE = True
except ModuleNotFoundError:
    REPORTLAB_AVAILABLE = False

def sanitize_filename(name: str) -> str:
    invalid = r'\/:*?"<>|'
    # eliminar caracteres inválidos y controlar espacios duplicados
    cleaned = "".join(c for c in name if c not in invalid).strip()
    # limitar longitud razonable
    return cleaned[:200] if cleaned else "documento"

def guardar_datos():
    nombre = entry_nombre.get().strip()
    apellido = entry_apellido.get().strip()
    rut = entry_rut.get().strip()
    equipo = entry_equipo.get().strip()
    imei = entry_imei.get().strip()
    fechae = entry_fecha_entrega.get().strip()
        # Validar fecha con formatos DD-MM-YYYY o DD/MM/YYYY
    from datetime import datetime
    fecha_valida = None
    for fmt in ('%d-%m-%Y', '%d/%m/%Y'):
        try:
            fecha_valida = datetime.strptime(fechae, fmt)
            break
        except ValueError:
            continue
    if not fecha_valida:
        messagebox.showerror("Validación", "Fecha inválida. Use formato DD-MM-YYYY o DD/MM/YYYY.")
        return
    anio = fecha_valida.year
    root.title(f"Recepción de Equipos v3 {anio} - GTRONCOSO")

    tipo_linea = entry_tipo_linea.get().strip()
    compania = entry_compañia.get().strip()
    codigo_cliente = entry_codigo_cliente.get().strip()
    telefono = entry_numero_telefono.get().strip()
    valor_cuota_inicial = entry_cuota_inicial.get().strip()

#VALIDACION DE DATOS:

    if not (nombre and apellido and compania and telefono and equipo and imei and fechae):
        messagebox.showerror("Validación", "Complete los campos obligatorios: Nombre, Apellido, Compañía, Número, Equipo, IMEI y Fecha.")
        return

    # Teléfono: sólo dígitos (se permiten espacios y + al inicio)
    t_clean = telefono.replace(" ", "").lstrip("+")
    if not t_clean.isdigit():
        messagebox.showerror("Validación", "Número de teléfono inválido. Ingrese sólo dígitos (opcional + al inicio).")
        return

    # IMEI: normalmente 14-16 dígitos (validación simple)
    imei_clean = imei.replace(" ", "")
    if not imei_clean.isdigit() or not (14 <= len(imei_clean) <= 16):
        messagebox.showerror("Validación", "IMEI inválido. Debe contener entre 14 y 16 dígitos.")
        return

    # RUT (validación simple de formato): espera algo como 12345678-9 o 12345678-K
    if rut:
        if "-" not in rut or len(rut.split("-")[-1]) == 0:
            messagebox.showerror("Validación", "RUT con formato inválido. Use formato 12345678-9 o similar.")
            return
        dv = rut.split("-")[-1]
        if not (dv.isdigit() or dv.lower() == "k"):
            messagebox.showerror("Validación", "Dígito verificador del RUT inválido.")
            return

    

    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))

    # Preparar texto para .txt
    if valor_cuota_inicial == '0' or not valor_cuota_inicial:
        texto_base = (
            f"Estimad@ {nombre},\n\n"
            f"Junto con saludar, según lo acordado, informo que el día {fechae}, fue entregado el equipo {equipo}, nuevo.\n\n"
            f"Este equipo quedará asociado a la línea {compania} N° {telefono} en modalidad de arriendo por 24 meses.\n\n"
            f"Compañía: {compania}.\nLínea: {telefono}.\nNombre usuario: {nombre} {apellido}.\n"
            f"Código de Cliente: {codigo_cliente}.\nEquipo: {equipo}.\nIMEI: {imei}.\nValor cuota inicial equipo: ${valor_cuota_inicial}.\n\n"
            "Se adjunta documento de recepción de equipo, el cual deberá firmar a través de la plataforma Rex+ cuando se encuentre habilitado, para nuestro respaldo.\n\n"
            "Debe contactar a HelpDesk (helpdesk@tecnolex.cl) para configurar el acceso a las aplicaciones corporativas.\n\n"
            "Por favor confirmar recepción de equipo.\n\nSaludos Cordiales,"
        )
    else:
        texto_base = (
            f"Estimad@ {nombre},\n\n"
            f"Junto con saludar, según lo acordado, informo que el día {fechae}, fue entregado el equipo {equipo}, nuevo.\n\n"
            f"Este equipo quedará asociado a la línea {compania} N° {telefono} en modalidad de arriendo por 24 meses.\n\n"
            f"Compañía: {compania}.\nLínea: {telefono}.\nNombre usuario: {nombre} {apellido}.\n"
            f"Código de Cliente: {codigo_cliente}.\nEquipo: {equipo}.\nIMEI: {imei}.\nValor cuota inicial equipo: ${valor_cuota_inicial}.-\n\n"
            "El equipo cuenta con un valor de cuota inicial, este será descontado de su liquidación de sueldo.\n\n"
            "Se adjunta documento de recepción de equipo, el cual deberá firmar a través de la plataforma Rex+ cuando se encuentre habilitado, para nuestro respaldo.\n\n"
            "Debe contactar a HelpDesk (helpdesk@tecnolex.cl) para configurar el acceso a las aplicaciones corporativas.\n\n"
            "Por favor confirmar recepción de equipo.\n\nSaludos Cordiales,"
        )

    txt_basename = sanitize_filename(f"Correo {nombre} {apellido}.txt")
    txt_path = os.path.join(base_dir, txt_basename)

    try:
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(texto_base)
    except PermissionError:
        messagebox.showerror("Error", f"No tiene permiso para guardar el archivo:\n{txt_path}")
        return
    except OSError as e:
        messagebox.showerror("Error", f"No se pudo crear el archivo de texto:\n{e}")
        return

    # Si reportlab no está disponible, avisar y terminar (archivo .txt ya creado)
    if not REPORTLAB_AVAILABLE:
        messagebox.showerror(
            "Falta dependencia",
            "La librería 'reportlab' no está instalada.\nInstala con:\n\npy -m pip install reportlab\n\nEl archivo .txt fue creado."
        )
        return
    
        # Preparar PDF usando reportlab
    safe_base = sanitize_filename(f"{nombre} {apellido}")
    pdf_basename = sanitize_filename(f"{safe_base}_Declaración_Recepción_Equipo_{anio}.pdf")
    pdf_path = os.path.join(base_dir, pdf_basename)

    doc = SimpleDocTemplate(pdf_path, pagesize=letter,
                            rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=72)

    styles = getSampleStyleSheet()
    from reportlab.lib.styles import ParagraphStyle

    story = []  # <-- agregar esta línea para inicializar la lista de elementos del documento

    titulo_style = ParagraphStyle(
        'TituloAzul',
        parent=styles['Title'],
        alignment=1,
        textColor=colors.HexColor('#0b3d91')  # azul marino
    )
    story.append(Paragraph('DECLARACIÓN RECEPCIÓN DE EQUIPO', titulo_style))
    story.append(Spacer(1, 22))

    # estilos independientes: left para texto normal, center para firma
    left_style = ParagraphStyle('Left', parent=styles['Normal'], alignment=0)   # izquierda
    center_style = ParagraphStyle('Center', parent=styles['Normal'], alignment=1)  # centrado

    story.append(Paragraph('✓ He leído y acepto los términos y condiciones estipulados en la Política Plan Telefonía Móvil Carey.', left_style))
    story.append(Spacer(1, 36))

    data = [
        ['Tipo de Línea', tipo_linea],
        ['Número', telefono],
        ['Equipo', equipo],
        ['IMEI', imei],
    ]
    table = Table(data, colWidths=[6 * cm, 10 * cm])
    table.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('BACKGROUND', (0, 0), (0, -1), colors.whitesmoke),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(table)
    story.append(Spacer(1, 36))

    # usar left_style para que queden alineados a la izquierda
    story.append(Paragraph(f'Usuario: {nombre} {apellido}', left_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph(f'Rut: {rut}', left_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph(f'Fecha de entrega: {fechae}', left_style))
    story.append(Spacer(1, 36))

    texto_legal = (
        "El Trabajador acepta y autoriza expresamente la confección, procesamiento, firma y remisión de este "
        "instrumento de manera electrónica, en soporte digital. En consecuencia, el Trabajador podrá suscribir "
        "este documento por cualquier medio electrónico que permita identificarle formalmente en los términos a "
        "que se refiere la Ley N° 19.799, incluida la remisión de un correo electrónico desde su casilla personal "
        "en señal de aprobación."
    )
    story.append(Paragraph(texto_legal, left_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph('Esta Declaración formará parte de su ficha personal del área de Remuneraciones y deberá ser firmada a través de REX+', left_style))
    story.append(Spacer(1, 90))

    # firma centrada usando center_style (no afecta left_style)
    story.append(Paragraph('__________________________', center_style))
    story.append(Spacer(1, 6))
    story.append(Paragraph(f'{nombre} {apellido}', center_style))

    try:
        doc.build(story)
    except PermissionError:
        messagebox.showerror("Error", f"No tiene permiso para crear el PDF:\n{pdf_path}")
        return
    except Exception as e:
        # guardar detalle para depuración
        try:
            err_file = os.path.join(base_dir, "error_generando_pdf.txt")
            with open(err_file, "w", encoding="utf-8") as ef:
                ef.write(str(e))
        except Exception:
            pass
        messagebox.showerror("Error", f"Error generando PDF:\n{e}")
        return

    messagebox.showinfo("Listo", f"Archivos guardados:\n{txt_path}\n{pdf_path}")

# TKINTER UI
root = tk.Tk()
root.title("Recepción de Equipos v3- Celulares G.T ")

frame = tk.Frame(root)
frame.pack(padx=20, pady=20, anchor="w")

label_compania = tk.Label(frame, text="Compañía:")
label_compania.grid(row=1, column=0, sticky="w")
entry_compañia = tk.Entry(frame)
entry_compañia.grid(row=1, column=1)

label_numero_telefono = tk.Label(frame, text="Número de Teléfono:")
label_numero_telefono.grid(row=2, column=0, sticky="w")
entry_numero_telefono = tk.Entry(frame)
entry_numero_telefono.grid(row=2, column=1)

label_nombre = tk.Label(frame, text="Nombre:")
label_nombre.grid(row=3, column=0, sticky="w")
entry_nombre = tk.Entry(frame)
entry_nombre.grid(row=3, column=1)

label_apellido = tk.Label(frame, text="Apellido:")
label_apellido.grid(row=4, column=0, sticky="w")
entry_apellido = tk.Entry(frame)
entry_apellido.grid(row=4, column=1)

label_rut = tk.Label(frame, text="RUT:")
label_rut.grid(row=5, column=0, sticky="w")
entry_rut = tk.Entry(frame)
entry_rut.grid(row=5, column=1)

label_tipo_linea = tk.Label(frame, text="Tipo de Línea:")
label_tipo_linea.grid(row=6, column=0, sticky="w")
entry_tipo_linea = tk.Entry(frame)
entry_tipo_linea.grid(row=6, column=1)

label_codigo_cliente = tk.Label(frame, text="Código de Cliente:")
label_codigo_cliente.grid(row=7, column=0, sticky="w")
entry_codigo_cliente = tk.Entry(frame)
entry_codigo_cliente.grid(row=7, column=1)

label_fecha_entrega = tk.Label(frame, text="Fecha de Entrega:")
label_fecha_entrega.grid(row=8, column=0, sticky="w")
entry_fecha_entrega = tk.Entry(frame)
entry_fecha_entrega.grid(row=8, column=1)

label_equipo = tk.Label(frame, text="Equipo:")
label_equipo.grid(row=9, column=0, sticky="w")
entry_equipo = tk.Entry(frame)
entry_equipo.grid(row=9, column=1)

label_imei = tk.Label(frame, text="IMEI:")
label_imei.grid(row=10, column=0, sticky="w")
entry_imei = tk.Entry(frame)
entry_imei.grid(row=10, column=1)

label_cuota_inicial = tk.Label(frame, text="Valor de Cuota Inicial:")
label_cuota_inicial.grid(row=11, column=0, sticky="w")
entry_cuota_inicial = tk.Entry(frame)
entry_cuota_inicial.grid(row=11, column=1)

boton_guardar = tk.Button(root, text="Guardar", command=guardar_datos)
boton_guardar.pack(pady=6)

boton_cerrar = tk.Button(root, text="Cerrar", command=root.destroy)
boton_cerrar.pack()

root.mainloop()