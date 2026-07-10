import os
from datetime import datetime
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from openpyxl import Workbook


class ReportGenerator:
    def __init__(self, df, analytics_data=None):
        self.df = df
        self.analytics_data = analytics_data or {}

    def generate_pdf_report(self, output_path='outputs/reports/executive_report.pdf'):
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        doc = SimpleDocTemplate(output_path, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []

        story.append(Paragraph('ShopSmart Executive Report', styles['Title']))
        story.append(Paragraph(f'Generated on {datetime.now().strftime("%Y-%m-%d %H:%M")}', styles['BodyText']))
        story.append(Spacer(1, 12))

        revenue = self.df['revenue'].sum() if 'revenue' in self.df.columns else 0
        story.append(Paragraph(f'Total Revenue: ₹{revenue:,.2f}', styles['Heading2']))
        story.append(Spacer(1, 12))

        if 'rfm' in self.analytics_data:
            rfm = self.analytics_data['rfm']
            seg_counts = rfm['segment'].value_counts().to_dict()
            story.append(Paragraph('Customer Segments', styles['Heading2']))
            story.append(Paragraph(f"Champions: {seg_counts.get('Champions', 0)}", styles['BodyText']))
            story.append(Paragraph(f"At Risk: {seg_counts.get('At Risk', 0)}", styles['BodyText']))
            story.append(Spacer(1, 12))

        doc.build(story)
        return output_path

    def generate_excel_report(self, output_path='outputs/reports/executive_report.xlsx'):
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        wb = Workbook()
        ws = wb.active
        ws.title = 'Summary'
        ws.append(['Metric', 'Value'])
        ws.append(['Total Orders', len(self.df)])
        ws.append(['Total Customers', self.df['customer_id'].nunique() if 'customer_id' in self.df.columns else 0])
        ws.append(['Total Revenue', self.df['revenue'].sum() if 'revenue' in self.df.columns else 0])

        if 'forecast' in self.analytics_data:
            ws.append(['Forecasted Revenue', self.analytics_data['forecast']['yhat'].tail(30).sum()])

        wb.save(output_path)
        return output_path
