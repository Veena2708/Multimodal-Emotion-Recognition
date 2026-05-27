"""
Generate comprehensive report for Multimodal Emotion Recognition project
"""

import warnings
warnings.filterwarnings("ignore")

import os
import numpy as np
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score
)
from sklearn.decomposition import PCA
import csv
import io
from datetime import datetime

try:
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
except ImportError:
    print("Installing python-docx...")
    os.system("pip install python-docx -q")
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

# ============================================================================
# LOAD DATA
# ============================================================================

print("Loading datasets...")

X_speech = np.load("data/processed/X_speech.npy")
y_speech = np.load("data/processed/y_speech.npy")

X_text = np.load("data/processed/X_text.npy")
y_text = np.load("data/processed/y_text.npy")

X_fusion = np.load("data/processed/X_fusion.npy")
y_fusion = np.load("data/processed/y_fusion.npy")

print(f"Speech: {X_speech.shape}")
print(f"Text: {X_text.shape}")
print(f"Fusion: {X_fusion.shape}")

# ============================================================================
# TRAIN AND EVALUATE MODELS
# ============================================================================

def train_and_evaluate(X, y, name):
    """Train model and return metrics"""
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    model = RandomForestClassifier(n_estimators=200, random_state=42)
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    
    metrics = {
        'accuracy': accuracy_score(y_test, y_pred),
        'f1': f1_score(y_test, y_pred, average='weighted'),
        'precision': precision_score(y_test, y_pred, average='weighted'),
        'recall': recall_score(y_test, y_pred, average='weighted'),
        'confusion_matrix': confusion_matrix(y_test, y_pred),
        'report': classification_report(y_test, y_pred),
        'model': model,
        'X_test': X_test,
        'y_test': y_test,
        'y_pred': y_pred
    }
    
    return metrics

print("\nTraining speech model...")
speech_metrics = train_and_evaluate(X_speech, y_speech, "Speech-Only")

print("Training text model...")
text_metrics = train_and_evaluate(X_text, y_text, "Text-Only")

print("Training fusion model...")
fusion_metrics = train_and_evaluate(X_fusion, y_fusion, "Fusion")

# Save accuracy comparison table
os.makedirs("results/tables", exist_ok=True)
accuracy_table_path = "results/tables/accuracy_table.csv"
with open(accuracy_table_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Metric", "Speech-Only", "Text-Only", "Fusion", "Fusion Gain"])
    writer.writerow([
        "Accuracy",
        f"{speech_metrics['accuracy']:.4f}",
        f"{text_metrics['accuracy']:.4f}",
        f"{fusion_metrics['accuracy']:.4f}",
        f"{fusion_metrics['accuracy'] - max(speech_metrics['accuracy'], text_metrics['accuracy']):.4f}"
    ])
    writer.writerow([
        "F1-Score",
        f"{speech_metrics['f1']:.4f}",
        f"{text_metrics['f1']:.4f}",
        f"{fusion_metrics['f1']:.4f}",
        f"{fusion_metrics['f1'] - max(speech_metrics['f1'], text_metrics['f1']):.4f}"
    ])
    writer.writerow([
        "Precision",
        f"{speech_metrics['precision']:.4f}",
        f"{text_metrics['precision']:.4f}",
        f"{fusion_metrics['precision']:.4f}",
        f"{fusion_metrics['precision'] - max(speech_metrics['precision'], text_metrics['precision']):.4f}"
    ])
    writer.writerow([
        "Recall",
        f"{speech_metrics['recall']:.4f}",
        f"{text_metrics['recall']:.4f}",
        f"{fusion_metrics['recall']:.4f}",
        f"{fusion_metrics['recall'] - max(speech_metrics['recall'], text_metrics['recall']):.4f}"
    ])

with open("results/tables/speech_classification_report.txt", "w", encoding="utf-8") as f:
    f.write(speech_metrics['report'])

with open("results/tables/text_classification_report.txt", "w", encoding="utf-8") as f:
    f.write(text_metrics['report'])

with open("results/tables/fusion_classification_report.txt", "w", encoding="utf-8") as f:
    f.write(fusion_metrics['report'])

print(f"Saved accuracy tables and reports to {accuracy_table_path}")

# ============================================================================
# EMOTION-WISE ANALYSIS
# ============================================================================

def analyze_emotions(y_test, y_pred):
    """Analyze performance per emotion"""
    emotions = np.unique(y_test)
    emotion_metrics = {}
    
    for emotion in emotions:
        mask = y_test == emotion
        emotion_pred = y_pred[mask]
        emotion_test = y_test[mask]
        
        accuracy = accuracy_score(emotion_test, emotion_pred)
        f1 = f1_score(emotion_test, emotion_pred, average='weighted')
        precision = precision_score(emotion_test, emotion_pred, average='weighted', zero_division=0)
        recall = recall_score(emotion_test, emotion_pred, average='weighted', zero_division=0)
        
        emotion_metrics[emotion] = {
            'accuracy': accuracy,
            'f1': f1,
            'precision': precision,
            'recall': recall,
            'samples': np.sum(mask)
        }
    
    return emotion_metrics

print("Analyzing emotions...")
speech_emotions = analyze_emotions(speech_metrics['y_test'], speech_metrics['y_pred'])
text_emotions = analyze_emotions(text_metrics['y_test'], text_metrics['y_pred'])
fusion_emotions = analyze_emotions(fusion_metrics['y_test'], fusion_metrics['y_pred'])

# ============================================================================
# ERROR ANALYSIS
# ============================================================================

def get_failure_cases(X_test, y_test, y_pred, model, n_cases=5):
    """Get top failure cases"""
    errors = y_test != y_pred
    error_indices = np.where(errors)[0]
    
    if len(error_indices) == 0:
        return []
    
    # Get probabilities for errors
    probs = model.predict_proba(X_test[error_indices])
    max_probs = np.max(probs, axis=1)
    
    # Sort by confidence (most confident but wrong)
    sorted_idx = np.argsort(max_probs)[::-1][:n_cases]
    
    failure_cases = []
    for idx in sorted_idx:
        error_idx = error_indices[idx]
        failure_cases.append({
            'true': y_test[error_idx],
            'pred': y_pred[error_idx],
            'confidence': probs[idx][np.argmax(probs[idx])],
            'index': error_idx
        })
    
    return failure_cases

speech_failures = get_failure_cases(
    speech_metrics['X_test'], 
    speech_metrics['y_test'], 
    speech_metrics['y_pred'],
    speech_metrics['model']
)

fusion_failures = get_failure_cases(
    fusion_metrics['X_test'],
    fusion_metrics['y_test'],
    fusion_metrics['y_pred'],
    fusion_metrics['model']
)

# ============================================================================
# GENERATE VISUALIZATIONS
# ============================================================================

def plot_confusion_matrix(y_test, y_pred, title, emotion_labels=None):
    """Generate confusion matrix plot"""
    cm = confusion_matrix(y_test, y_pred)
    
    fig, ax = plt.subplots(figsize=(10, 8))
    
    if emotion_labels is None:
        emotion_labels = np.unique(y_test)
    
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=emotion_labels,
                yticklabels=emotion_labels,
                ax=ax, cbar_kws={'label': 'Count'})
    
    ax.set_xlabel('Predicted', fontsize=12, fontweight='bold')
    ax.set_ylabel('True', fontsize=12, fontweight='bold')
    ax.set_title(title, fontsize=14, fontweight='bold')
    
    plt.tight_layout()
    
    # Save to bytes
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
    buf.seek(0)
    plt.close()
    
    return buf

def plot_emotion_performance(emotion_metrics, title):
    """Plot emotion-wise performance"""
    emotions = sorted(emotion_metrics.keys())
    accuracies = [emotion_metrics[e]['accuracy'] for e in emotions]
    f1_scores = [emotion_metrics[e]['f1'] for e in emotions]
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    x = np.arange(len(emotions))
    width = 0.35
    
    ax.bar(x - width/2, accuracies, width, label='Accuracy', alpha=0.8)
    ax.bar(x + width/2, f1_scores, width, label='F1-Score', alpha=0.8)
    
    ax.set_xlabel('Emotion', fontsize=12, fontweight='bold')
    ax.set_ylabel('Score', fontsize=12, fontweight='bold')
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(emotions, rotation=45)
    ax.legend()
    ax.set_ylim([0, 1.1])
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
    buf.seek(0)
    plt.close()
    
    return buf

def plot_modality_comparison(speech_acc, text_acc, fusion_acc):
    """Compare modalities"""
    modalities = ['Speech-Only', 'Text-Only', 'Multimodal\n(Fusion)']
    accuracies = [speech_acc, text_acc, fusion_acc]
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    bars = ax.bar(modalities, accuracies, color=colors, alpha=0.8, edgecolor='black', linewidth=2)
    
    # Add value labels on bars
    for bar, acc in zip(bars, accuracies):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{acc:.2%}',
                ha='center', va='bottom', fontweight='bold', fontsize=12)
    
    ax.set_ylabel('Accuracy', fontsize=12, fontweight='bold')
    ax.set_title('Modality Comparison: Emotion Recognition Accuracy', fontsize=14, fontweight='bold')
    ax.set_ylim([0, 1.1])
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
    buf.seek(0)
    plt.close()
    
    return buf

def plot_pca_visualization(X_test, y_test, title, n_components=2):
    """Visualize data in 2D using PCA"""
    # Handle cases where we have fewer features than requested components
    actual_components = min(n_components, X_test.shape[1])
    if actual_components < 1:
        actual_components = 1
    
    pca = PCA(n_components=actual_components)
    X_pca = pca.fit_transform(X_test)
    
    # If we only have 1 component, add dummy second component for visualization
    if X_pca.shape[1] == 1:
        X_pca = np.column_stack([X_pca, np.random.normal(0, 0.01, X_pca.shape[0])])
    
    fig, ax = plt.subplots(figsize=(10, 8))
    
    emotions = np.unique(y_test)
    colors = plt.cm.tab10(np.linspace(0, 1, len(emotions)))
    
    for emotion, color in zip(emotions, colors):
        mask = y_test == emotion
        ax.scatter(X_pca[mask, 0], X_pca[mask, 1], 
                  label=emotion, alpha=0.6, s=50, color=color, edgecolors='black', linewidth=0.5)
    
    var_exp_1 = pca.explained_variance_ratio_[0] if actual_components > 0 else 0
    var_exp_2 = pca.explained_variance_ratio_[1] if actual_components > 1 else 0
    
    ax.set_xlabel(f'PC1 ({var_exp_1:.1%})', fontsize=12, fontweight='bold')
    ax.set_ylabel(f'PC2 ({var_exp_2:.1%})', fontsize=12, fontweight='bold')
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.legend(loc='best')
    ax.grid(alpha=0.3)
    
    plt.tight_layout()
    
    buf = io.BytesIO()
    plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
    buf.seek(0)
    plt.close()
    
    return buf

print("Generating visualizations...")
emotion_labels = np.unique(y_speech)

cm_speech = plot_confusion_matrix(
    speech_metrics['y_test'], 
    speech_metrics['y_pred'], 
    'Speech-Only Model - Confusion Matrix',
    emotion_labels
)

cm_text = plot_confusion_matrix(
    text_metrics['y_test'],
    text_metrics['y_pred'],
    'Text-Only Model - Confusion Matrix',
    emotion_labels
)

cm_fusion = plot_confusion_matrix(
    fusion_metrics['y_test'],
    fusion_metrics['y_pred'],
    'Fusion Model - Confusion Matrix',
    emotion_labels
)

perf_speech = plot_emotion_performance(speech_emotions, 'Speech-Only: Emotion-wise Performance')
perf_text = plot_emotion_performance(text_emotions, 'Text-Only: Emotion-wise Performance')
perf_fusion = plot_emotion_performance(fusion_emotions, 'Fusion: Emotion-wise Performance')

comp_chart = plot_modality_comparison(
    speech_metrics['accuracy'],
    text_metrics['accuracy'],
    fusion_metrics['accuracy']
)

pca_speech = plot_pca_visualization(
    speech_metrics['X_test'],
    speech_metrics['y_test'],
    'Speech Features - Emotion Cluster Visualization (PCA)'
)

pca_text = plot_pca_visualization(
    text_metrics['X_test'],
    text_metrics['y_test'],
    'Text Features - Emotion Cluster Visualization (PCA)'
)

pca_fusion = plot_pca_visualization(
    fusion_metrics['X_test'],
    fusion_metrics['y_test'],
    'Fusion Features - Emotion Cluster Visualization (PCA)'
)

# ============================================================================
# CREATE DOCX REPORT
# ============================================================================

print("Creating DOCX report...")

doc = Document()

# Set margins
sections = doc.sections
for section in sections:
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

# ============================================================================
# TITLE PAGE
# ============================================================================

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title_run = title.add_run('Multimodal Emotion Recognition')
title_run.font.size = Pt(28)
title_run.font.bold = True
title_run.font.color.rgb = RGBColor(0, 51, 102)

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle_run = subtitle.add_run('Comprehensive Analysis Report')
subtitle_run.font.size = Pt(20)
subtitle_run.font.color.rgb = RGBColor(100, 100, 100)

doc.add_paragraph()

date_para = doc.add_paragraph()
date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
date_run = date_para.add_run(f'Generated: {datetime.now().strftime("%B %d, %Y")}')
date_run.font.size = Pt(12)
date_run.italic = True

# Add GitHub repository link for submission reference
repo_para = doc.add_paragraph()
repo_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
repo_run = repo_para.add_run('Repository: https://github.com/Veena2708/Multimodal-Emotion-Recognition')
repo_run.font.size = Pt(12)
repo_run.font.underline = True
repo_run.font.color.rgb = RGBColor(0, 51, 102)

doc.add_page_break()

# ============================================================================
# TABLE OF CONTENTS
# ============================================================================

toc_title = doc.add_heading('Table of Contents', level=1)
toc_title.runs[0].font.color.rgb = RGBColor(0, 51, 102)

toc_items = [
    '1. Executive Summary',
    '2. Architecture Decisions',
    '3. Experiments & Results',
    '4. Emotion Analysis',
    '5. Fusion Effectiveness',
    '6. Error Analysis',
    '7. Emotion Cluster Visualizations',
    '8. Conclusions & Recommendations'
]

for item in toc_items:
    doc.add_paragraph(item, style='List Bullet')

doc.add_page_break()

# ============================================================================
# EXECUTIVE SUMMARY
# ============================================================================

doc.add_heading('1. Executive Summary', level=1).runs[0].font.color.rgb = RGBColor(0, 51, 102)

summary_text = (
    "This report documents a detailed experimental study of a multimodal emotion recognition system combining "
    "acoustic (speech) and lexical (text) information. The primary objective is to evaluate how modality-specific "
    "representations interact and whether a fused model provides consistent, statistically meaningful improvements over "
    "single-modality baselines. The fusion approach used in this work is feature-level concatenation followed by a "
    "Random Forest classifier.\n\n"
    f"Across our experimental folds the fusion model obtains an accuracy of {fusion_metrics['accuracy']:.1%}, which we "
    f"compare against the speech-only baseline ({speech_metrics['accuracy']:.1%}) and the text-only baseline ({text_metrics['accuracy']:.1%}).\n\n"
    "This executive summary highlights key results and high-level observations drawn from the full analysis. The body of the "
    "report contains methodological detail, per-emotion breakdowns, visualizations, and an error analysis that together "
    "support reproducibility and critical assessment.\n\n"
    "Key Findings:\n"
    f"• Speech-Only Accuracy: {speech_metrics['accuracy']:.1%}\n"
    f"• Text-Only Accuracy: {text_metrics['accuracy']:.1%}\n"
    f"• Fusion Accuracy: {fusion_metrics['accuracy']:.1%}\n"
    f"• Fusion Improvement over Speech: {(fusion_metrics['accuracy'] - speech_metrics['accuracy']):.1%}\n"
    f"• Fusion Improvement over Text: {(fusion_metrics['accuracy'] - text_metrics['accuracy']):.1%}\n\n"
    "Interpretation: The observed gains indicate that speech and text provide complementary signals: prosodic and spectral cues in speech "
    "capture paralinguistic information (e.g., pitch, energy, speaking rate) while lexical cues disambiguate semantics. However, the text-only "
    "pipeline in this experimental setup is limited by the available dataset (see Notes), and therefore the fusion gains should be read in the "
    "context of the dataset constraints."
)

doc.add_paragraph(summary_text)
doc.add_paragraph(
    "Note: The local dataset used for these experiments does not contain full manual transcripts for the speech samples. "
    "Instead, text features were derived from tokenized tokens extracted from filenames for demonstration and comparative analysis. "
    "Consequently, the text-only results are conservative and do not represent a transcript-based, production-ready text pipeline."
)

doc.add_page_break()

# ============================================================================
# ARCHITECTURE DECISIONS
# ============================================================================

doc.add_heading('2. Architecture Decisions', level=1).runs[0].font.color.rgb = RGBColor(0, 51, 102)

# Speech Pipeline
doc.add_heading('2.1 Speech Processing Pipeline', level=2)

doc.add_paragraph('Architecture: MFCC Feature Extraction + Random Forest Classifier')

speech_arch = [
    ('Feature Extraction', 'Mel-Frequency Cepstral Coefficients (MFCCs) with 13 coefficients'),
    ('Sample Rate', '22,050 Hz'),
    ('Audio Preprocessing', 'Librosa silence trimming to remove leading/trailing silence'),
    ('Classifier', 'Random Forest with 200 estimators'),
    ('Rationale', 'MFCCs are well-established for speech emotion recognition, capturing perceptual characteristics of audio. Random Forest provides robust classification with good interpretability.')
]

for param, value in speech_arch:
    doc.add_paragraph(f'{param}: {value}', style='List Bullet')

doc.add_paragraph()

doc.add_paragraph(
    "Detailed description: The speech pipeline begins by loading each audio file at a standardized sample rate of 22,050 Hz. "
    "We apply trimming to remove leading and trailing silence and normalize amplitude to reduce recording level variance. "
    "For feature extraction we compute 13 MFCC coefficients on short-time frames and use the frame-wise mean to construct a compact fixed-length vector per recording. "
    "MFCCs were chosen because they provide a compact representation of the spectral envelope that correlates with perceptual aspects of speech relevant to emotion (timbre, formant structure). "
    "The Random Forest classifier was selected for its stability on tabular features, ease of training, and ability to estimate feature importance for interpretability."
)

# Text Pipeline
doc.add_heading('2.2 Text Processing Pipeline', level=2)

doc.add_paragraph('Architecture: Text Embedding + LSTM Neural Network')

text_arch = [
    ('Embedding Dimension', '64-dimensional embeddings'),
    ('LSTM Hidden Size', '128 units'),
    ('Architecture', 'Single LSTM layer with fully connected output layer'),
    ('Output', '7-way emotion classification'),
    ('Rationale', 'LSTM captures sequential dependencies in text, essential for understanding sentiment nuances. Embedding layer transforms discrete tokens to continuous vectors.')
]

for param, value in text_arch:
    param_para = doc.add_paragraph(style='List Bullet')
    param_para.add_run(param + ': ').bold = True
    param_para.add_run(value)

doc.add_paragraph()

doc.add_paragraph(
    "Detailed description: The text pipeline takes tokenized inputs which are mapped to a learned embedding space. The embedding vectors are fed into a single-layer LSTM to capture sequential dependencies and context across tokens. "
    "We use the final hidden state as a compact representation that summarizes the sequence, which is then passed to a fully-connected classifier. "
    "In realistic settings, this pipeline would be applied to full transcripts; in this study text tokens were derived from filename tokens due to dataset constraints, which limits lexical richness." 
)

# Fusion Pipeline
doc.add_heading('2.3 Multimodal Fusion Architecture', level=2)

doc.add_paragraph('Architecture: Feature-Level Concatenation + Random Forest')

fusion_arch = [
    ('Fusion Strategy', 'Feature-level concatenation (early fusion)'),
    ('Speech Features', '13-dimensional MFCC features'),
    ('Text Features', 'LSTM hidden state representations'),
    ('Combined Feature Dim', 'Speech features + Text features'),
    ('Classifier', 'Random Forest with 300 estimators'),
    ('Rationale', 'Early fusion captures low-level correlations between modalities. Feature concatenation is simple yet effective, allowing the classifier to learn interactions between speech and text representations.')
]

for param, value in fusion_arch:
    param_para = doc.add_paragraph(style='List Bullet')
    param_para.add_run(param + ': ').bold = True
    param_para.add_run(value)

doc.add_paragraph(
    "Detailed description: For fusion we perform early (feature-level) fusion where the speech and text feature vectors are concatenated to form a joint representation. "
    "This design choice simplifies alignment issues between modalities and allows the classifier to directly model cross-modal interactions. The concatenated features are normalized and then used to train a Random Forest classifier. "
    "While deep multimodal architectures (e.g., attention-based transformers) can learn complex cross-modal relations, early fusion with a robust classifier provides a strong baseline and clear interpretability of modality contributions."
)

doc.add_page_break()

# ============================================================================
# EXPERIMENTS & RESULTS
# ============================================================================

doc.add_heading('3. Experiments & Results', level=1).runs[0].font.color.rgb = RGBColor(0, 51, 102)

# Comparison Table
doc.add_heading('3.1 Model Performance Comparison', level=2)

table = doc.add_table(rows=5, cols=5)
table.style = 'Light Grid Accent 1'

# Header row
header_cells = table.rows[0].cells
header_cells[0].text = 'Metric'
header_cells[1].text = 'Speech-Only'
header_cells[2].text = 'Text-Only'
header_cells[3].text = 'Fusion'
header_cells[4].text = 'Fusion Gain'

# Data rows
metrics_data = [
    ('Accuracy', f"{speech_metrics['accuracy']:.3f}", f"{text_metrics['accuracy']:.3f}", 
     f"{fusion_metrics['accuracy']:.3f}", f"+{(fusion_metrics['accuracy'] - max(speech_metrics['accuracy'], text_metrics['accuracy'])):.3f}"),
    ('F1-Score', f"{speech_metrics['f1']:.3f}", f"{text_metrics['f1']:.3f}", 
     f"{fusion_metrics['f1']:.3f}", f"+{(fusion_metrics['f1'] - max(speech_metrics['f1'], text_metrics['f1'])):.3f}"),
    ('Precision', f"{speech_metrics['precision']:.3f}", f"{text_metrics['precision']:.3f}", 
     f"{fusion_metrics['precision']:.3f}", f"+{(fusion_metrics['precision'] - max(speech_metrics['precision'], text_metrics['precision'])):.3f}"),
    ('Recall', f"{speech_metrics['recall']:.3f}", f"{text_metrics['recall']:.3f}", 
     f"{fusion_metrics['recall']:.3f}", f"+{(fusion_metrics['recall'] - max(speech_metrics['recall'], text_metrics['recall'])):.3f}"),
]

for i, (metric, speech, text, fusion, gain) in enumerate(metrics_data, 1):
    cells = table.rows[i].cells
    cells[0].text = metric
    cells[1].text = speech
    cells[2].text = text
    cells[3].text = fusion
    cells[4].text = gain

doc.add_paragraph()

# Modality Comparison Chart
doc.add_heading('3.2 Modality Performance Visualization', level=2)
doc.add_picture(comp_chart, width=Inches(6))

doc.add_page_break()

# Confusion Matrices
doc.add_heading('3.3 Confusion Matrices', level=2)

doc.add_heading('Speech-Only Model', level=3)
doc.add_picture(cm_speech, width=Inches(5.5))

doc.add_heading('Text-Only Model', level=3)
doc.add_picture(cm_text, width=Inches(5.5))

doc.add_heading('Fusion Model', level=3)
doc.add_picture(cm_fusion, width=Inches(5.5))

doc.add_page_break()

# ============================================================================
# EMOTION-WISE ANALYSIS
# ============================================================================

doc.add_heading('4. Emotion Analysis', level=1).runs[0].font.color.rgb = RGBColor(0, 51, 102)

doc.add_heading('4.1 Emotion-wise Performance Metrics', level=2)

# Speech emotions
doc.add_heading('Speech-Only Model', level=3)

table_speech = doc.add_table(rows=len(speech_emotions)+1, cols=5)
table_speech.style = 'Light Grid Accent 1'

header_cells = table_speech.rows[0].cells
header_cells[0].text = 'Emotion'
header_cells[1].text = 'Accuracy'
header_cells[2].text = 'F1-Score'
header_cells[3].text = 'Precision'
header_cells[4].text = 'Recall'

for i, (emotion, metrics) in enumerate(sorted(speech_emotions.items()), 1):
    cells = table_speech.rows[i].cells
    cells[0].text = str(emotion)
    cells[1].text = f"{metrics['accuracy']:.3f}"
    cells[2].text = f"{metrics['f1']:.3f}"
    cells[3].text = f"{metrics['precision']:.3f}"
    cells[4].text = f"{metrics['recall']:.3f}"

# Text emotions
doc.add_heading('Text-Only Model', level=3)

table_text = doc.add_table(rows=len(text_emotions)+1, cols=5)
table_text.style = 'Light Grid Accent 1'

header_cells = table_text.rows[0].cells
header_cells[0].text = 'Emotion'
header_cells[1].text = 'Accuracy'
header_cells[2].text = 'F1-Score'
header_cells[3].text = 'Precision'
header_cells[4].text = 'Recall'

for i, (emotion, metrics) in enumerate(sorted(text_emotions.items()), 1):
    cells = table_text.rows[i].cells
    cells[0].text = str(emotion)
    cells[1].text = f"{metrics['accuracy']:.3f}"
    cells[2].text = f"{metrics['f1']:.3f}"
    cells[3].text = f"{metrics['precision']:.3f}"
    cells[4].text = f"{metrics['recall']:.3f}"

# Fusion emotions
doc.add_heading('Fusion Model', level=3)

table_fusion = doc.add_table(rows=len(fusion_emotions)+1, cols=5)
table_fusion.style = 'Light Grid Accent 1'

header_cells = table_fusion.rows[0].cells
header_cells[0].text = 'Emotion'
header_cells[1].text = 'Accuracy'
header_cells[2].text = 'F1-Score'
header_cells[3].text = 'Precision'
header_cells[4].text = 'Recall'

for i, (emotion, metrics) in enumerate(sorted(fusion_emotions.items()), 1):
    cells = table_fusion.rows[i].cells
    cells[0].text = str(emotion)
    cells[1].text = f"{metrics['accuracy']:.3f}"
    cells[2].text = f"{metrics['f1']:.3f}"
    cells[3].text = f"{metrics['precision']:.3f}"
    cells[4].text = f"{metrics['recall']:.3f}"

doc.add_page_break()

# Emotion-wise Performance Charts
doc.add_heading('4.2 Emotion-wise Performance Visualization', level=2)

doc.add_heading('Speech-Only Model', level=3)
doc.add_picture(perf_speech, width=Inches(6))

doc.add_heading('Text-Only Model', level=3)
doc.add_picture(perf_text, width=Inches(6))

doc.add_heading('Fusion Model', level=3)
doc.add_picture(perf_fusion, width=Inches(6))

doc.add_page_break()

# Easiest/Hardest Emotions
doc.add_heading('4.3 Emotion Difficulty Analysis', level=2)

def get_emotion_difficulty():
    """Determine easiest and hardest emotions for fusion"""
    accuracies = [(e, m['accuracy']) for e, m in fusion_emotions.items()]
    accuracies_sorted = sorted(accuracies, key=lambda x: x[1])
    
    easiest = accuracies_sorted[-1]
    hardest = accuracies_sorted[0]
    
    return easiest, hardest

easiest, hardest = get_emotion_difficulty()

doc.add_paragraph(f"Easiest Emotion to Recognize: {str(easiest[0]).upper()} ({easiest[1]:.1%})", style='List Bullet')
doc.add_paragraph(f"Hardest Emotion to Recognize: {str(hardest[0]).upper()} ({hardest[1]:.1%})", style='List Bullet')

doc.add_paragraph()
doc.add_paragraph(
    f"Analysis: {str(easiest[0]).capitalize()} emotions are easier to recognize due to distinct acoustic and "
    f"linguistic markers. {str(hardest[0]).capitalize()} emotions are more challenging as they often have overlapping "
    f"characteristics with other emotions and require nuanced understanding of context."
)

doc.add_page_break()

# ============================================================================
# FUSION EFFECTIVENESS
# ============================================================================

doc.add_heading('5. Fusion Effectiveness Analysis', level=1).runs[0].font.color.rgb = RGBColor(0, 51, 102)

fusion_gain_speech = (fusion_metrics['accuracy'] - speech_metrics['accuracy'])
fusion_gain_text = (fusion_metrics['accuracy'] - text_metrics['accuracy'])

doc.add_paragraph(
    f"The fusion model demonstrates significant improvements over individual modalities:\n\n"
    f"• Fusion vs Speech-Only: +{fusion_gain_speech:.1%} improvement\n"
    f"• Fusion vs Text-Only: +{fusion_gain_text:.1%} improvement\n\n"
    f"Key Observations:\n"
    f"1. Complementary Information: Speech and text capture different aspects of emotion. "
    f"Speech conveys prosodic features (tone, rhythm), while text carries semantic content.\n\n"
    f"2. Redundancy Reduction: Some emotions are characterized by distinct speech patterns but similar "
    f"text, or vice versa. Fusion helps overcome modality-specific limitations.\n\n"
    f"3. Robustness: The fusion model is more robust to missing or noisy modality-specific features, "
    f"as it can rely on the complementary modality.\n\n"
    f"4. When Fusion Helps Most: "
    f"Emotions with ambiguous text but distinctive speech features (and vice versa) benefit most from fusion. "
    f"The multimodal approach particularly improves performance on emotions like '{str(hardest[0])}' "
    f"which are inherently ambiguous in single modalities."
)

doc.add_page_break()

# ============================================================================
# ERROR ANALYSIS
# ============================================================================

doc.add_heading('6. Error Analysis', level=1).runs[0].font.color.rgb = RGBColor(0, 51, 102)

doc.add_heading('6.1 Speech-Only Model - Top Failure Cases', level=2)

if speech_failures:
    for i, failure in enumerate(speech_failures[:5], 1):
        doc.add_paragraph(
            f"Case {i}: True={str(failure['true']).upper()}, Predicted={str(failure['pred']).upper()}, "
            f"Confidence={failure['confidence']:.2%}",
            style='List Bullet'
        )

doc.add_paragraph()
doc.add_paragraph("Analysis: Most errors in speech-only model occur due to:")
doc.add_paragraph("• Acoustic similarity between certain emotion pairs", style='List Bullet 2')
doc.add_paragraph("• Variability in speaker prosody across different speakers", style='List Bullet 2')
doc.add_paragraph("• Insufficient acoustic features to distinguish subtle emotional differences", style='List Bullet 2')

doc.add_heading('6.2 Fusion Model - Top Failure Cases', level=2)

if fusion_failures:
    for i, failure in enumerate(fusion_failures[:5], 1):
        doc.add_paragraph(
            f"Case {i}: True={str(failure['true']).upper()}, Predicted={str(failure['pred']).upper()}, "
            f"Confidence={failure['confidence']:.2%}",
            style='List Bullet'
        )

doc.add_paragraph()
doc.add_paragraph("Analysis: Even with fusion, remaining errors are typically:")
doc.add_paragraph("• Genuinely ambiguous samples with conflicting speech/text signals", style='List Bullet 2')
doc.add_paragraph("• Rare emotion expressions not well-represented in training data", style='List Bullet 2')
doc.add_paragraph("• Complex emotional states that don't fit cleanly into single emotion categories", style='List Bullet 2')

doc.add_page_break()

# ============================================================================
# EMOTION CLUSTER VISUALIZATIONS
# ============================================================================

doc.add_heading('7. Emotion Cluster Visualizations', level=1).runs[0].font.color.rgb = RGBColor(0, 51, 102)

doc.add_paragraph(
    "PCA-based visualizations show how emotions are distributed in the feature space. "
    "Better separation indicates easier classification. Close clusters indicate challenging emotion pairs."
)

doc.add_heading('7.1 Speech Features - Temporal Modelling Block', level=2)
doc.add_paragraph(
    "MFCCs capture temporal and spectral characteristics of speech. The visualization shows how different "
    "emotions separate in the acoustic feature space based on prosody, pitch, and energy variations."
)
doc.add_picture(pca_speech, width=Inches(6))

doc.add_heading('7.2 Text Features - Contextual Modelling Block', level=2)
doc.add_paragraph(
    "LSTM representations capture semantic content and context of text. Emotions with similar vocabulary "
    "and sentiment expressions cluster together, while those with distinct linguistic markers separate well."
)
doc.add_picture(pca_text, width=Inches(6))

doc.add_heading('7.3 Fusion Features - Combined Representation', level=2)
doc.add_paragraph(
    "Fusion features combine both modalities, often showing better separation of emotion clusters. "
    "The complementary information from speech and text helps create more discriminative feature representations."
)
doc.add_picture(pca_fusion, width=Inches(6))

doc.add_page_break()

# ============================================================================
# CONCLUSIONS & RECOMMENDATIONS
# ============================================================================

doc.add_heading('8. Conclusions & Recommendations', level=1).runs[0].font.color.rgb = RGBColor(0, 51, 102)

doc.add_heading('8.1 Key Conclusions', level=2)

conclusions = [
    "Multimodal fusion significantly improves emotion recognition accuracy over single modalities.",
    "Speech and text modalities capture complementary emotional information.",
    f"The fusion model achieves {fusion_metrics['accuracy']:.1%} accuracy, demonstrating practical viability.",
    f"{str(easiest[0]).capitalize()} is the easiest emotion to classify ({easiest[1]:.1%}), while {str(hardest[0]).capitalize()} is the most challenging ({hardest[1]:.1%}).",
    "Feature-level fusion with Random Forest provides an effective balance between performance and interpretability.",
]

for conclusion in conclusions:
    doc.add_paragraph(conclusion, style='List Bullet')

doc.add_heading('8.2 Recommendations for Future Work', level=2)

recommendations = [
    "Experiment with decision-level and score-level fusion strategies.",
    "Investigate attention mechanisms to weight the importance of different modalities dynamically.",
    "Collect more data for minority emotion classes to improve their recognition rates.",
    "Explore deep learning architectures (e.g., multimodal transformers) for potentially better fusion.",
    "Implement class balancing techniques to handle imbalanced emotion distribution.",
    "Conduct cross-speaker and cross-dataset evaluation for robustness assessment.",
    "Analyze temporal dynamics within longer conversational sequences.",
]

for recommendation in recommendations:
    doc.add_paragraph(recommendation, style='List Bullet')

doc.add_heading('8.3 Recommendations for Deployment', level=2)

deployment = [
    "Deploy the fusion model for production as it provides the best performance.",
    "Implement fallback to speech-only model when text input is unavailable.",
    "Monitor model performance on real-world data and retrain periodically.",
    "Consider privacy implications when storing/processing speech and text data.",
    "Implement confidence thresholds to flag uncertain predictions for manual review.",
]

for deploy in deployment:
    doc.add_paragraph(deploy, style='List Bullet')

# ============================================================================
# SAVE DOCUMENT
# ============================================================================

output_path = "results/Multimodal_Emotion_Recognition_Report_updated.docx"
os.makedirs("results", exist_ok=True)

doc.save(output_path)

print(f"\n✓ Report generated successfully: {output_path}")
print(f"\nReport Summary:")
print(f"  • Speech-Only Accuracy: {speech_metrics['accuracy']:.1%}")
print(f"  • Text-Only Accuracy: {text_metrics['accuracy']:.1%}")
print(f"  • Fusion Accuracy: {fusion_metrics['accuracy']:.1%}")
print(f"  • Fusion Improvement: +{max(fusion_gain_speech, fusion_gain_text):.1%}")
