"""Generate 15 original invoice fixtures and their source-field labels."""
import io
import json
from decimal import Decimal
from pathlib import Path

import pymupdf
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

from ai_bootcamp.invoices import ROOT, money


def main():
    folder=ROOT/'day15'; invoices=folder/'invoices';invoices.mkdir(parents=True,exist_ok=True)
    truth={}
    for number in range(1,16):
        taxable=Decimal(1000+number*125);rate=Decimal([5,12,18][number%3]);same=number%2==1
        half=money(taxable*rate/200);igst=Decimal('0') if same else money(taxable*rate/100)
        cgst=sgst=half if same else Decimal('0')
        total=taxable+cgst+sgst+igst
        if number==14: total+=Decimal('7.00') # Intentional invoice arithmetic error.
        row={'invoice_id':f'INV-2026-{number:03}','invoice_date':f'2026-12-{number:02}',
            'supplier_name':f'Equipment Supplies {number:02}', 'supplier_gstin':None if number==15 else '29ABCDE1234F1Z5',
            'supplier_state':'29','place_of_supply':'29' if same else '33',
            'items':[{'description':'Equipment service kit','quantity':'2','unit_price':str(money(taxable/2)),'line_total':str(money(taxable))}],
            'taxable_value':str(money(taxable)),'gst_rate':str(rate),'cgst':str(money(cgst)),
            'sgst':str(money(sgst)),'igst':str(money(igst)),'grand_total':str(money(total))}
        name=f'invoice-{number:02}.pdf';truth[name]=row
        memory=io.BytesIO();c=canvas.Canvas(memory,pagesize=(595,842))
        c.setTitle(row['invoice_id']+' - training sample')
        c.setFillColorRGB(.06,.16,.25);c.rect(0,752,595,90,fill=1,stroke=0)
        c.setFillColorRGB(1,1,1);c.setFont('Helvetica-Bold',23);c.drawString(42,797,'TAX INVOICE')
        c.setFont('Helvetica',10);c.drawString(42,775,'Original bootcamp fixture | INR | Not valid for payment')
        c.setFillColorRGB(.1,.15,.2);c.setFont('Helvetica',11)
        details=[('Invoice ID',row['invoice_id']),('Invoice date',row['invoice_date']),('Supplier',row['supplier_name']),
            ('Supplier GSTIN',row['supplier_gstin'] or ''),('Supplier state',row['supplier_state']),('Place of supply',row['place_of_supply'])]
        y=713
        for label,value in details:
            c.drawString(42,y,f'{label}: {value}');y-=27
        c.setFillColorRGB(.92,.95,.97);c.rect(36,465,523,56,fill=1,stroke=0)
        c.setFillColorRGB(.1,.15,.2);c.setFont('Helvetica',10)
        item=row['items'][0]
        c.drawString(42,489,f"Item: {item['description']} | Qty: {item['quantity']} | Unit: {item['unit_price']} | Net: {item['line_total']}")
        c.setFont('Helvetica',11);y=425
        for label,field in [('Taxable value','taxable_value'),('GST rate','gst_rate'),('CGST','cgst'),('SGST','sgst'),('IGST','igst'),('Grand total','grand_total')]:
            c.drawString(42,y,f'{label}: {row[field]}');y-=29
        c.setStrokeColorRGB(.7,.76,.8);c.line(42,177,553,177)
        c.setFont('Helvetica',9);c.setFillColorRGB(.35,.4,.45)
        c.drawString(42,156,'Synthetic identifiers and amounts for extraction and arithmetic tests only.')
        c.drawString(42,139,'Fixture 13 is raster-only; 14 has an incorrect total; 15 omits the GSTIN.')
        c.showPage();c.save();data=memory.getvalue()
        if number==13:
            with pymupdf.open(stream=data,filetype='pdf') as document:
                png=document[0].get_pixmap(dpi=150).tobytes('png')
            scanned=io.BytesIO();scan=canvas.Canvas(scanned,pagesize=(595,842))
            scan.drawImage(ImageReader(io.BytesIO(png)),0,0,width=595,height=842);scan.showPage();scan.save();data=scanned.getvalue()
        (invoices/name).write_bytes(data)
    (folder/'ground_truth.json').write_text(json.dumps(truth,indent=2)+'\n',encoding='utf-8')
    print('Generated 15 invoices, including one raster-only PDF and two validation exceptions.')

if __name__=='__main__': main()
