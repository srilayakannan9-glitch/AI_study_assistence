from pypdf import PdfReader#opens the file
reader=PdfReader("CMOS_sample_pdf.pdf")
text=""
for page in reader.pages:#read pages
    text+= page.extract_text()+"\n"#extact the text frm pdf
print("total pages:",len(reader.pages))
print("total characters:",len(text))
print(text[:500])#display the text
