from reportlab.pdfgen import canvas

pdf = canvas.Canvas("sample.pdf")

pdf.drawString(100, 750, "Welcome to Multi-Tenant RAG Platform.")
pdf.drawString(100, 720, "This is a sample document for testing PDF extraction.")
pdf.drawString(100, 690, "Each organisation can upload its own documents.")

pdf.save()

print("Sample PDF created successfully!")