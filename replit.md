# JobFit - AI-Powered Resume Builder & ATS Analyzer

## Overview

JobFit is a comprehensive web application that helps job seekers create, analyze, and optimize their resumes using AI technology. The platform provides three core functionalities: a guided resume builder, an ATS (Applicant Tracking System) compatibility analyzer, and an AI-powered resume optimizer that tailors resumes to specific job descriptions. Built with Flask and integrated with Google's Gemini AI, the application offers real-time feedback and intelligent content enhancement to improve job application success rates.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Template Engine**: Jinja2 templating with Bootstrap 5 for responsive UI
- **Client-Side Interactivity**: Vanilla JavaScript for file uploads, drag-and-drop functionality, and dynamic form interactions
- **UI Framework**: Bootstrap 5 with Font Awesome icons for consistent styling
- **Component Structure**: Modular HTML templates extending a base layout for maintainability

### Backend Architecture
- **Web Framework**: Flask with a single-file application structure for simplicity
- **File Processing**: Multi-format document parsing supporting PDF (via PyPDF2 and pdfplumber) and DOCX (via python-docx)
- **AI Integration**: Google Gemini 2.5 Pro API for resume analysis, ATS scoring, and content optimization
- **Session Management**: Flask sessions with configurable secret key for temporary data storage
- **Error Handling**: Comprehensive file validation and fallback mechanisms for document parsing

### Data Processing Pipeline
- **Document Extraction**: Dual-library approach for PDF text extraction (pdfplumber primary, PyPDF2 fallback)
- **Content Analysis**: Structured AI prompts requesting JSON responses for consistent data format
- **File Management**: Temporary file handling with secure filename generation and size limits (16MB max)

### Security Measures
- **File Validation**: Whitelist-based file extension checking (PDF, DOCX only)
- **Input Sanitization**: Werkzeug secure filename utility for uploaded files
- **Content Limits**: Maximum file size enforcement and request validation

### API Design
- **REST Endpoints**: Standard HTTP methods for file uploads and analysis requests
- **Response Format**: JSON-based API responses for frontend consumption
- **Content Types**: Multi-format support for both file uploads and text input

## External Dependencies

### AI Services
- **Google Gemini API**: Primary AI service for resume analysis and optimization using the gemini-2.5-pro model
- **Authentication**: API key-based authentication with environment variable configuration

### Document Processing Libraries
- **PyPDF2**: PDF text extraction library for backup parsing
- **pdfplumber**: Primary PDF processing library with enhanced text extraction capabilities
- **python-docx**: Microsoft Word document (.docx) parsing and text extraction
- **ReportLab**: PDF generation library for creating downloadable resume documents

### Web Framework Dependencies
- **Flask**: Core web framework with built-in templating and routing
- **Werkzeug**: WSGI utility library for secure file handling and utilities
- **Bootstrap 5**: Frontend CSS framework delivered via CDN
- **Font Awesome**: Icon library for UI enhancement via CDN

### Development Dependencies
- **Pydantic**: Data validation and serialization for AI API responses
- **Logging**: Python standard library for application monitoring and debugging

### Infrastructure Requirements
- **Environment Variables**: GEMINI_API_KEY for AI service authentication, SESSION_SECRET for Flask sessions
- **File System**: Local uploads directory for temporary file storage during processing
- **Memory Management**: In-memory file processing with BytesIO for PDF generation