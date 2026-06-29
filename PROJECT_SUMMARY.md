# InstaGuardian - Project Summary

## Academic Project Overview

**Project Title**: AI-Powered Cyberbullying and Textual Harassment Detection System (InstaGuardian)

**Type**: MCA Final Year Project

**Objective**: Build a complete social media platform with AI-powered comment moderation to detect and prevent cyberbullying.

## Technical Implementation

### Machine Learning Approach

**Algorithm**: TF-IDF Vectorization + Logistic Regression
- **Why Classical ML?**: Interpretable, explainable, no GPU required, suitable for academic presentation
- **Dataset**: Kaggle Jigsaw Toxic Comment Classification (8,000 samples)
- **Performance**: Accuracy ~85-90%, F1-Score ~80-85%
- **Severity Levels**: HIGH (≥0.75), MEDIUM (0.40-0.74), LOW (<0.40)

### System Architecture

**Backend**: Django REST Framework
- User authentication and management
- Post and comment management
- AI inference integration
- Admin moderation tools

**Frontend**: React + Vite + Tailwind CSS
- Instagram-like UI/UX
- Real-time comment analysis feedback
- Admin dashboard

**Database**: SQLite (development), PostgreSQL-ready

### Key Features

1. **AI Comment Moderation**
   - Real-time toxicity detection
   - Automatic strike management
   - Severity-based classification

2. **Harassment Strike System**
   - Maximum 5 strikes allowed
   - Automatic commenting restriction
   - Strike reduction on self-deletion

3. **Reporting System**
   - User-initiated reports
   - Admin review workflow
   - Permanent audit trail

4. **Admin Dashboard**
   - Statistics overview
   - Comment moderation
   - Report management

## Academic Presentation Points

### Why This Approach?

1. **Classical ML over Deep Learning**
   - More interpretable for academic defense
   - Faster inference
   - Lower computational requirements
   - Easier to explain decision-making process

2. **TF-IDF Vectorization**
   - Captures word importance
   - Handles context through n-grams
   - Standard approach for text classification

3. **Logistic Regression**
   - Probabilistic output (confidence scores)
   - Clear decision boundaries
   - Well-understood algorithm

### System Workflow

```
User posts comment
    ↓
AI analyzes (TF-IDF + Logistic Regression)
    ↓
Toxicity detected?
    ├─ Yes → Increment strike → Check limit → Restrict if needed
    └─ No → Allow comment
    ↓
User can report → Admin reviews → Final decision
```

### Innovation Points

1. **Automatic Strike Management**: No manual intervention needed
2. **Severity-Based Classification**: Differentiates between levels of toxicity
3. **Self-Correction Mechanism**: Users can reduce strikes by deleting toxic comments
4. **Permanent Audit Trail**: Reports never deleted, only status updated

## Testing Scenarios

1. **Safe Comment**: Should pass through without issues
2. **Toxic Comment**: Should be flagged, strike incremented
3. **Multiple Strikes**: Should restrict commenting after 5 strikes
4. **Self-Deletion**: Should reduce strike count
5. **Reporting**: Should create report for admin review
6. **Admin Moderation**: Should update report status

## Future Enhancements

- Multi-language support
- Image-based toxicity detection
- Advanced analytics dashboard
- Real-time notifications
- Mobile application

## Conclusion

This project demonstrates a complete end-to-end system integrating:
- Full-stack web development
- Machine learning implementation
- Real-time AI inference
- Automated moderation systems
- Admin management tools

All components are production-ready with no TODOs or placeholders.

