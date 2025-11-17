"""
Test export functionality
"""

from src.exporters import PDFExporter, WordExporter
from datetime import datetime

# Sample BRD markdown
test_brd_markdown = """
# Business Requirements Document

## Project Overview

**Project Name:** E-Commerce Platform Upgrade
**Version:** 1.0
**Date:** November 17, 2025

This project aims to upgrade the existing e-commerce platform to support increased traffic and improved user experience.

## Business Objectives

1. Increase platform capacity to handle 10,000 concurrent users
2. Reduce page load times by 50%
3. Improve checkout conversion rate by 20%

## Functional Requirements

### FR-001: User Authentication
The system shall authenticate users via email and password with two-factor authentication support.

**Acceptance Criteria:**
- Users can register with valid email addresses
- Password must meet complexity requirements
- 2FA can be enabled/disabled by users
- Session timeout after 30 minutes of inactivity

### FR-002: Product Search
The system shall provide advanced search functionality with filters for category, price range, and ratings.

**Acceptance Criteria:**
- Search results display within 2 seconds
- Filters can be combined
- Results can be sorted by relevance, price, or rating

## Non-Functional Requirements

### NFR-001: Performance
The system shall respond to user requests within 2 seconds for 95% of transactions under peak load.

### NFR-002: Security
All user data must be encrypted at rest and in transit using industry-standard encryption (AES-256, TLS 1.3).

### NFR-003: Availability
The system shall maintain 99.9% uptime during business hours (6 AM - 11 PM EST).

## Requirements Summary

| Category | Count | Priority |
|----------|-------|----------|
| Functional Requirements | 2 | High |
| Non-Functional Requirements | 3 | High |
| **Total** | **5** | - |

## Stakeholders

| Role | Name | Department |
|------|------|------------|
| Product Owner | Sarah Johnson | Product Management |
| Tech Lead | Michael Chen | Engineering |
| QA Manager | Emily Rodriguez | Quality Assurance |

## Assumptions & Dependencies

### Assumptions
- Cloud infrastructure will be available for deployment
- Current database schema can be migrated without data loss
- Third-party payment gateway will support new requirements

### Dependencies
- Completion of infrastructure upgrade (scheduled for Q1 2026)
- API documentation from payment provider
- User acceptance testing by product team

## Risks

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Database migration issues | High | Medium | Perform dry-run migration in staging environment |
| Third-party API downtime | Medium | Low | Implement fallback mechanisms and monitoring |
| Resource availability | Medium | Medium | Secure backup resources from external vendors |

---

**Document prepared by:** AI-Driven BRD Generator
**Generated:** November 17, 2025
"""

# Test metadata
test_metadata = {
    'project_name': 'E-Commerce Platform Upgrade',
    'tdf_id': 'TDF-2025-001',
    'version': '1.0',
    'author': 'AI-Driven BRD Generator',
    'date': datetime.now().strftime('%B %d, %Y'),
    'description': 'Comprehensive BRD for e-commerce platform modernization project'
}

print("=" * 80)
print("TESTING EXPORT FUNCTIONALITY")
print("=" * 80)
print()

# Test PDF Export
print("1. Testing PDF Export...")
pdf_exporter = PDFExporter()
try:
    pdf_path = pdf_exporter.export_brd_to_pdf(
        test_brd_markdown,
        filename='test_export_ecommerce',
        metadata=test_metadata
    )
    print(f"   ✓ PDF exported successfully to: {pdf_path}")
except Exception as e:
    print(f"   ✗ PDF export failed: {str(e)}")
    import traceback
    traceback.print_exc()

print()

# Test Word Export
print("2. Testing Word Export...")
word_exporter = WordExporter()
try:
    word_path = word_exporter.export_brd_to_word(
        test_brd_markdown,
        filename='test_export_ecommerce',
        metadata=test_metadata
    )
    print(f"   ✓ Word exported successfully to: {word_path}")
except Exception as e:
    print(f"   ✗ Word export failed: {str(e)}")
    import traceback
    traceback.print_exc()

print()
print("=" * 80)
print("EXPORT TEST COMPLETE")
print("=" * 80)
print()
print("Check the 'outputs/exports' directory for generated files.")
