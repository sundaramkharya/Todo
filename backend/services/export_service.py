"""
Export service for todos in various formats (JSON, CSV, PDF)
"""
import json
import csv
import io
from datetime import datetime
from typing import List, Dict, Any
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch


class ExportService:
    """Service for exporting todos in different formats"""
    
    @staticmethod
    def export_json(todos: List[Any]) -> bytes:
        """
        Export todos to JSON format
        
        Args:
            todos: List of Todo objects
            
        Returns:
            bytes: JSON data as bytes
        """
        try:
            todos_data = [todo.to_dict() if hasattr(todo, 'to_dict') else todo for todo in todos]
            json_data = json.dumps(todos_data, indent=2, default=str)
            return json_data.encode('utf-8')
        except Exception as e:
            raise ValueError(f"Error generating JSON export: {str(e)}")
    
    @staticmethod
    def export_csv(todos: List[Any]) -> bytes:
        """
        Export todos to CSV format
        
        Args:
            todos: List of Todo objects
            
        Returns:
            bytes: CSV data as bytes
        """
        try:
            output = io.StringIO()
            
            if not todos:
                # Return empty CSV with headers
                writer = csv.writer(output)
                writer.writerow([
                    'ID', 'Title', 'Description', 'Completed', 'Priority',
                    'Due Date', 'Created At', 'Updated At', 'User ID', 'Category', 'Tags'
                ])
                return output.getvalue().encode('utf-8')
            
            # Get field names from first todo
            first_todo = todos[0]
            if hasattr(first_todo, 'to_dict'):
                fieldnames = first_todo.to_dict().keys()
            else:
                fieldnames = first_todo.keys()
            
            writer = csv.DictWriter(output, fieldnames=fieldnames)
            writer.writeheader()
            
            for todo in todos:
                if hasattr(todo, 'to_dict'):
                    todo_dict = todo.to_dict()
                    # Convert tags list to comma-separated string for CSV
                    if 'tags' in todo_dict and isinstance(todo_dict['tags'], list):
                        todo_dict['tags'] = ', '.join(todo_dict['tags'])
                    writer.writerow(todo_dict)
                else:
                    writer.writerow(todo)
            
            return output.getvalue().encode('utf-8')
        except Exception as e:
            raise ValueError(f"Error generating CSV export: {str(e)}")
    
    @staticmethod
    def export_pdf(todos: List[Any]) -> bytes:
        """
        Export todos to PDF format
        
        Args:
            todos: List of Todo objects
            
        Returns:
            bytes: PDF data as bytes
        """
        try:
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=letter)
            story = []
            styles = getSampleStyleSheet()
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                textColor=colors.HexColor('#2c3e50'),
                spaceAfter=30,
                alignment=1  # Center alignment
            )
            title = Paragraph("Todo List Export", title_style)
            story.append(title)
            story.append(Spacer(1, 0.2*inch))
            
            # Export date
            date_style = ParagraphStyle(
                'ExportDate',
                parent=styles['Normal'],
                fontSize=10,
                textColor=colors.HexColor('#7f8c8d'),
                alignment=1
            )
            export_date = Paragraph(
                f"Exported on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                date_style
            )
            story.append(export_date)
            story.append(Spacer(1, 0.3*inch))
            
            if not todos:
                no_data = Paragraph("No todos found", styles['Normal'])
                story.append(no_data)
            else:
                # Prepare table data
                table_data = [['ID', 'Title', 'Completed', 'Priority', 'Due Date', 'Category']]
                
                for todo in todos:
                    if hasattr(todo, 'to_dict'):
                        todo_dict = todo.to_dict()
                    else:
                        todo_dict = todo
                    
                    row = [
                        str(todo_dict.get('id', '')),
                        str(todo_dict.get('title', ''))[:50],  # Truncate long titles
                        'Yes' if todo_dict.get('completed', False) else 'No',
                        str(todo_dict.get('priority', '')),
                        todo_dict.get('due_date', '')[:10] if todo_dict.get('due_date') else '',
                        str(todo_dict.get('category', '')) or ''
                    ]
                    table_data.append(row)
                
                # Create table
                table = Table(table_data, colWidths=[0.5*inch, 2.5*inch, 0.8*inch, 0.8*inch, 1*inch, 1*inch])
                table.setStyle(TableStyle([
                    # Header row
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('TOPPADDING', (0, 0), (-1, 0), 12),
                    
                    # Data rows
                    ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                    ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
                    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 1), (-1, -1), 9),
                    ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
                ]))
                
                story.append(table)
                
                # Add summary
                story.append(Spacer(1, 0.3*inch))
                summary_style = ParagraphStyle(
                    'Summary',
                    parent=styles['Normal'],
                    fontSize=10,
                    textColor=colors.HexColor('#2c3e50')
                )
                total = len(todos)
                completed = sum(1 for t in todos if (t.to_dict() if hasattr(t, 'to_dict') else t).get('completed', False))
                summary_text = f"Total: {total} | Completed: {completed} | Pending: {total - completed}"
                summary = Paragraph(summary_text, summary_style)
                story.append(summary)
            
            # Build PDF
            doc.build(story)
            buffer.seek(0)
            return buffer.getvalue()
        except Exception as e:
            raise ValueError(f"Error generating PDF export: {str(e)}")
    
    @staticmethod
    def get_mime_type(format: str) -> str:
        """
        Get MIME type for export format
        
        Args:
            format: Export format (json, csv, pdf)
            
        Returns:
            str: MIME type
        """
        mime_types = {
            'json': 'application/json',
            'csv': 'text/csv',
            'pdf': 'application/pdf'
        }
        return mime_types.get(format.lower(), 'application/octet-stream')
    
    @staticmethod
    def get_file_extension(format: str) -> str:
        """
        Get file extension for export format
        
        Args:
            format: Export format (json, csv, pdf)
            
        Returns:
            str: File extension
        """
        return format.lower()

