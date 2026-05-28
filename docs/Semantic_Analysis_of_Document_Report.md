# Semantic Analysis of Document

**An Intelligent Evaluation System for Handwritten Student Submissions using AI and NLP**

---

## ABSTRACT

Semantic Analysis of Document is an intelligent evaluation system designed to automate the assessment of handwritten student submissions using artificial intelligence and natural language processing. Developed using Python and Streamlit, the system aims to enhance the grading process by providing a fast, consistent, and unbiased platform for both students and educators.

The primary objective of Assignment Grader is to streamline the evaluation of handwritten assignments through automated extraction, correction, summarization, and grading of student content. Students upload scanned answer sheets in various formats (images, PDFs, DOCX), which are processed using Tesseract OCR for text extraction. The extracted text is then grammatically corrected using LanguageTool and summarized using transformer-based models. Educators input reference summaries, and the system calculates semantic similarity between the student's and teacher's versions using TF-IDF and cosine similarity. Based on this score, the system automatically assigns marks to the student.

Assignment Grader ensures reliable backend processing by leveraging well-established Python libraries and tools for OCR, text analysis, and evaluation. The user interface, built with Streamlit, offers a responsive and user-friendly experience for both students and teachers, with distinct portals and real-time feedback on submissions.

By automating manual grading tasks, Assignment Grader reduces human effort, increases efficiency, and promotes fairness in student evaluations. The system is scalable, secure, and adaptable for integration into existing academic workflows—redefining the traditional approach to assignment assessment in educational institutions.

---

## TABLE OF CONTENTS

| Serial No. | Topic | Page No. |
|------------|-------|----------|
| 1 | Introduction | 1-5 |
| 2 | Literature Survey | 6-8 |
| 3 | System Study | 9-11 |
| 4 | System Analysis | 12-15 |
| 5 | Methodology | 16-17 |
| 6 | System Design | 18-19 |
| 7 | Detailed Design | 20-22 |
| 8 | System Implementation | 23-27 |
| 9 | System Testing | 28-31 |
| 10 | Result and Analysis | 32-33 |
| 11 | Conclusion | 34 |
| 12 | Future Enhancement | 35 |
| | Bibliography | |

---

## Chapter 1 — Introduction

### 1.1 Project Introduction

In today's data-driven academic landscape, Handwritten Text Extraction Systems have become game-changing technology, transforming the process of digitizing handwritten educational materials, processing, and assessment. While historical pen-and-paper submissions continue to persist, the necessity for automated, intelligent systems to close the gap between digital input and processing has become more critical. "Semantic Analysis of Document," aims to leverage the power of state-of-the-art computer vision and natural language processing (NLP) to enable effective and smart processing of handwritten homework.

"Semantic Analysis of Document" is a powerful and easy-to-use platform that serves the needs of academic institutions, educators, and learners. On its core, the system mechanizes the extraction of handwritten content from scanned submission of assignments with advanced image processing and Optical Character Recognition (OCR) methods. This decreases human labor, accelerates assessment procedures, and maintains uniformity in evaluation.

For educators and administrators, "Semantic Analysis of Document" provides detailed tools for handling, assessing, and storing student work. The system accommodates batch image processing, immediate monitoring of progress, and analytics report generation, giving educators data on students' trends of performance and assignment quality.

For students, the platform offers a simplified submission process. They can submit handwritten assignments as photographs or scanned images, which automatically get transformed into editable and analyzable format. The system carries out intelligent spell checking, semantic analysis, and summarization of content to make the submitted content clear, coherent, and complete.

One of the most important features of "Semantic Analysis of Document" is its assessment module, which employs semantic similarity algorithms to compare the extracted content with expected answers or rubrics. This not only facilitates fair and automated marking but also allows for rich feedback to assist students in enhancing their academic writing and knowledge.

"Semantic Analysis of Document" is versatile across various educational settings—school, college, or online learning platforms. By combining advanced AI technologies with conventional learning workflows, it revolutionizes assignment grading and positions efficiency, accuracy, and innovation at the center of contemporary learning.

### 1.2 Problem Description

The conventional processes of assignment evaluations are confronted with serious challenges in the modern, more digitalized learning environment. Despite the ongoing adoption of handwritten submissions in educational institutions and universities, institutions are hindered by the handicaps of manual processing and assessment techniques. An exclusive Handwritten Text Extraction System has a potential to solve these problems:

- **Manual and Error-Proneness in Evaluation:** Instructors typically assess handwritten assignments manually, a time-consuming and error-prone exercise. Human errors have the potential to cause variable grading, late feedback, and added workload, particularly for large class sizes.

- **Problem of Archiving and Retrieval:** Storage in physical form of handwritten papers creates problems of space, management, and accessibility. Previous assignments or examination of a student's academic history are cumbersome and inefficient to acquire without digital formats.

- **Limited Feedback and Personalization:** Hand grading techniques seldom provide elaborate, fact-based feedback. This restricts the potential for learners to comprehend their errors and correct them. Also, there is minimal scope for student-specific insights derived from content analysis.

- **Incompatibility with Digital Learning Ecosystems:** Handwritten reports cannot be merged into contemporary LMS environments or data-based learning systems easily. This makes analytics, automatic tracking, and performance assessments more difficult.

- **Accessibility Barriers:** Physical submissions by students can cause difficulties in distance learning setups, particularly if teachers are not present. Likewise, remote bulk handling by teachers can pose logistical challenges.

A Handwritten Text Extraction System addresses this by scanning handwritten material using OCR and NLP processes. By automating this process, efficiency, accuracy, and accessibility in marking assignments are increased, allowing for end-to-end conversion from analog methods to smart digital processes.

### 1.3 Objectives

The aim of this project is to overcome the shortcomings of conventional assignment assessment by creating a complete Handwritten Text Extraction System. The precise objectives are as follows:

- **Automate Handwritten Text Recognition:** Create an intelligent system that can properly extract text from photographed or scanned handwritten assignments using sophisticated OCR and image processing methods.

- **Digitize and Archive Submissions:** Facilitate seamless automation of physical handwritten submissions to digital form for convenient storage, retrieval, and long-term archiving, enabling paperless academic processes.

- **Streamline Evaluation and Grading:** Utilize NLP-based semantic evaluation and similarity scoring to automatically evaluate the quality and relevance of extracted text based on predefined answers or rubrics, minimizing manual grading effort and enhancing consistency.

- **Provide Actionable Feedback:** Incorporate grammar and spelling correction features to scan and improve the clarity and accuracy of student answers, providing actionable feedback to facilitate learning enhancement.

- **Increase User Accessibility and Experience:** Implement a user-friendly interface whereby students can comfortably upload handwritten submissions and receive results with ease, while instructors can track, review, and maintain evaluations with ease.

- **Enable Scalability and Flexibility:** Develop a scalable system that can manage large numbers of assignment submissions at different levels and fields of study, maintaining consistency in multiple learning environments.

- **Foster Technological Integration into Education:** Utilize AI and NLP technologies to transform the conventional assignment process, promoting innovation and ensuring assessment practices converge with education digital transformation objectives.

These goals outline the strategic course of action of the "Semantic Analysis of Document" project, aimed at improving the accuracy, efficiency, and accessibility of assignment assessment in order to address the changing needs of educators and students in a technology-enabled educational setting.

### 1.4 Challenges

In implementing a Handwritten Text Extraction System for Assignments, several challenges must be addressed to ensure accuracy, efficiency, and widespread usability. These challenges include:

- **Handwriting Variability and Recognition Accuracy:** Handwriting styles vary greatly across individuals in terms of alignment, slant, spacing, and legibility. Developing an OCR system that can accurately recognize such variations without significant errors is a major technical challenge.

- **Image Quality and Preprocessing:** Assignment images captured by scanning or photographing could be plagued with faults like low light, low resolution, shadow, or background noise. Optimal text extraction with consistent performance necessitates effective image preprocessing and enhancement.

- **Semantic Evaluation Complexity:** Precise semantic similarity scoring by evaluating the extracted text with model answers or rubrics with the help of NLP-based semantic similarity scoring is complicated. Preserving meaning while considering varying linguistic nuances and context is necessary for unbiased as well as effective grading.

- **User Acceptance and Training:** Teachers and learners might experience a learning curve while moving from legacy assessment methodologies to an automated environment. Proper onboarding, training, and support are crucial to ensure effective acceptance and trust in the system.

- **System Integration and Interoperability:** The handwritten text extraction program must be interoperable with multiple input formats (e.g., JPEG, PNG, PDF) and should integrate well with current learning platforms or Learning Management Systems (LMS) if there is a need.

- **Scalability and Performance:** Handling vast amounts of handwritten assignments in batch or real-time mode demands optimal system design. Avoiding delays in performance, particularly during the peak submission times, is essential to ensure user happiness.

- **Data Security and Confidentiality:** Since the system processes sensitive academic material and student information, enforcing strong security measures is required. Protecting the data from unauthorized access, offering encrypted storage, and following data protection laws are important responsibilities.

Mitigating these challenges is essential to the success and efficacy of the "Semantic Analysis of Document" system, allowing it to provide scalable, accurate, and reliable handwritten assignment processing in the educational environment.

---

## Chapter 2 — Literature Survey

In recent years, the field of handwritten text extraction and semantic analysis has witnessed substantial advancements, playing a crucial role in document digitization, academic evaluations, and natural language understanding.

Tüselmann and Fink [1] emphasized the potential of neural models in processing handwritten document images, highlighting that deep learning architectures can accurately interpret semantic meaning from unstructured handwritten input.

Similarly, Maulud et al. [2] outlined the evolution of semantic analysis in natural language processing, underscoring its importance in extracting contextual meaning and supporting intelligent feedback mechanisms in education systems.

Mejia et al. [3] explored semantic relationships through citation networks and semantic topic modeling, suggesting that such approaches can enhance the relevance and contextual evaluation of extracted handwritten content.

Hassani et al. [4] proposed the use of nonnegative matrix factorization combined with latent semantic analysis (LSA) to uncover latent topics and structures within large text datasets, which is particularly relevant in analyzing answers from handwritten scripts.

Verma [5] introduced a hybrid segmentation framework (S2 Chunking) that integrates spatial and semantic analysis for more accurate document segmentation, a technique highly applicable in parsing handwritten assignments line by line or by paragraph structure.

Rahayuningsih [6] further explored semantic analysis in legal documents, proving that structured semantic models can be effectively adapted for complex, domain-specific handwritten content such as academic responses or formal scripts.

Istama et al. [7] applied semantic techniques to metaphor analysis in lyrics, showcasing the versatility of semantic models across varied content types, including creative or subjective handwritten responses.

Adjabi [8] proposed a semantic similarity method using word embeddings to detect anomalous documents, which could be extended to identify irrelevant or off-topic responses in handwritten submissions.

Shaushenova et al. [9] evaluated various machine learning techniques for optimizing keyword coverage using semantic data, providing insights into improving content evaluation by comparing recognized handwritten text against ideal semantic criteria.

Qi et al. [10] performed a comparative analysis of latent semantic analysis and correspondence analysis on document-term matrices, offering valuable metrics to determine which method yields more meaningful interpretations in context-heavy handwritten datasets.

Nair et al. [11] conducted a comprehensive survey on the clustering of research documents, focusing on semantic analysis and keyword extraction to enhance the organization and retrieval of information, which is essential for categorizing student responses in educational systems.

Onah et al. [12] proposed a data-driven approach combining latent semantic analysis (LSA) with LDA topic modeling for automatic summarization, demonstrating the potential of hybrid models in effectively condensing and interpreting large volumes of textual data, including content derived from handwritten documents.

Rajalakshmi et al. [13] applied LSA-based techniques to summarize news articles, offering a method that can be adapted for academic content summarization, thereby assisting educators in quickly evaluating student-written responses.

Similarly, Tanfouri and Jarray [14] introduced a hybrid summarization model integrating genetic algorithms with LSA, aiming to select the most semantically relevant sentences—a technique that can be leveraged to generate concise summaries of handwritten essays or descriptive answers.

Additionally, Litaina et al. [15] investigated the application of large language models (LLMs) for semantic analysis in the legal domain, paving the way for more context-aware processing of complex, unstructured documents, including historical and handwritten legal records.

Collectively, these studies underscore the growing relevance of semantic understanding in handwritten text recognition systems, especially in educational contexts. The integration of OCR with intelligent NLP models enables not only the digitization of student work but also facilitates automated assessment, plagiarism detection, and personalized feedback, bridging the gap between human evaluation and machine intelligence.

---

## Chapter 3 — System Study

### 3.1 Existing System and Its Limitations

Handwritten assignment evaluation methods used traditionally and most of the current text recognition systems are not good enough to meet the needs of today's education. There are basic OCR tools available, but they are usually generic and not customized for academic content assessment. These systems have some limitations:

- **Limited Recognition Accuracy:** Current OCR software does not perform well in varied handwriting, particularly cursive or uneven scripts, resulting in inaccurate or incomplete text retrieval. This impacts the dependability of automated testing noticeably.

- **Lack of Educational Context:** The majority of handwritten text recognition software is not intended for academic assessment use. They do not accommodate rubric-based grading, semantic content comparison, or error analysis, which restricts their function in an educational context.

- **Manual Evaluation Dependence:** Without intelligent automation, the teacher has to evaluate manually extracted content, negating the reason for digitization and diminishing gains in efficiency.

- **User Interface Limitations:** Most existing systems do not have a specialized, intuitive interface for the teacher and student. Non-specialized or complicated interfaces lead to lower usability and an increased learning curve, deterring frequent usage.

- **Scalability and Performance:** Current tools are incapable of processing in bulk efficiently, which is important during peak academic seasons when many assignments are submitted at once.

- **Absence of Feedback Mechanisms:** Standard systems do not offer students constructive, automated feedback regarding content quality, grammar, or relevance. This reduces chances of learning and self-enhancement.

- **Security and Data Handling Issues:** With non-encryption or failure to meet data protection standards, current systems would fail to provide sufficient security for student data and academic documents.

These constraints highlight the requirement for a dedicated, smart, and user-focused Handwritten Text Extraction System—one that can successfully identify handwritten text, evaluate it semantically, and present actionable insights for educators and learners alike.

### 3.2 Suggested System and Its Goals

The suggested Handwritten Text Extraction and Assessment System is expected to overcome the shortcomings of current manual and general OCR-based systems by providing an intelligent, automatic, and education-oriented platform. This system is set to increase the speed, precision, and efficiency of assignment grading and enhance the overall experience of educators and students. The goals of this system are as follows:

- **Automated Text Recognition:** Build a strong OCR engine designed particularly to precisely recognize text from diverse handwriting forms typical of student submissions, enhancing dependability and minimizing the effort required for manual corrections.

- **Educational Content Evaluation:** Incorporate NLP-based methods to analyze the extracted text against model solutions with semantic similarity, providing equitable, uniform, and context-sensitive evaluation of student answers.

- **Digital Assignment Management:** Make it possible for students to upload scanned handwritten assignments using an easy interface and enable instructors to comment, annotate, and grade them in an efficient digital framework.

- **Constructive Feedback Generation:** Incorporate grammar and spelling correction functions to enable students to receive customized feedback on their work to learn through self-reflection and ongoing improvement.

- **Improved Usability and Accessibility:** Create a user-friendly system accessible on all devices that favors both instructors and students, promoting seamless navigation, minimal training, and accessible usage for users of diverse technical ability.

- **Scalable Architecture:** Design the system to handle a high quantity of assignment submissions efficiently, rendering it suitable for institutions of different sizes without sacrificing performance or precision.

This suggested system aims to streamline assignment assessment processes through the leverage of OCR and natural language processing, hence advocating for a more efficient, equitable, and technologically embedded method of learning.

### 3.3 Feasibility Study

Feasibility was studied in detail to assess the workability and efficiency of applying the Handwritten Text Extraction and Evaluation System to academic assignments. Three areas were targeted in the study: operational, legal, and schedule feasibility. The findings are as follows:

- **Operational Feasibility:** The system, as suggested, is operationally feasible and has an easy and effective interface for students to submit handwritten assignments and for teachers to view and mark them. By processing text recognition, grammar checking, and semantic scoring automatically, the system minimizes manual intervention and increases workflow effectiveness for educational institutions.

- **Legal Viability:** The system is implemented in line with data privacy and academic integrity guidelines. It provides secure processing and storage of student data and assignment material, in line with relevant regulations like the General Data Protection Regulation (GDPR) and educational data protection standards. This guarantees legal compliance with sensitive academic data handling.

- **Schedule Feasibility:** With an Agile development approach, the system will be developed in iterative cycles such that there can be ongoing feedback, timely feature releases, and efficient management of time. This process keeps the project on track and adjusts to any shifts in requirements or institutional necessities.

Overall, the feasibility study established that the Handwritten Text Extraction and Evaluation System is both feasible and beneficial to contemporary educational environments. It holds the potential to simplify assignment processing, improve academic evaluation precision, and facilitate scalable deployment across various educational institutions.

---

## Chapter 4 — System Analysis

### 4.1 Requirement Specifications (SRS)

The Software Requirement Specifications (SRS) document outlines the complete functionality, behavior, and constraints of the proposed Handwritten Text Extraction and Evaluation System. It acts as a thorough road map for the software solution's conception, creation, and deployment. The SRS fully defines what the system will do, the expected performance standards, and the environment in which it will operate.

### 4.2 Functional Requirements

Functional requirements describe the key operations that the system must support to meet its objectives. The functional requirements for this project include:

**Text Extraction**
- The system should automatically extract text from uploaded handwritten images using an OCR engine trained on diverse handwriting styles.
- Extracted text should be stored and made accessible to the instructor for review.

**Text Correction and Evaluation**
- The system must integrate spelling and grammar correction tools to refine extracted content.
- Semantic analysis should be applied to compare extracted text against model answers and assign marks accordingly.

**Instructor Interface**
- Instructors should be able to review extracted text, view original uploads, and override automatic evaluations if necessary.

**Device Compatibility**
- The system should work seamlessly across mobile devices and desktops to ensure maximum accessibility and ease of use.

### 4.3 Non-Functional Requirements

Non-functional requirements define the quality attributes and overall system performance standards. These include:

**Performance**
- The system should handle simultaneous uploads and text extraction without lag.
- Fast turnaround times for dashboard interactions, feedback display, and OCR processing.

**Usability**
- Simple and clean UI for all users, requiring minimal training.
- Clear navigation, instructional messages, and error feedback to support non-technical users.

**Scalability**
- Architecture should support increasing numbers of students, assignments, and instructors without degradation in performance.

**Reliability**
- High availability with robust error detection, logging, and recovery features.
- Backup mechanisms for submissions and evaluation data.

**Compatibility**
- Support for major operating systems (Windows, macOS, Linux) and browsers (Chrome, Firefox, Edge).
- Adaptability to various screen sizes (responsive design).

### 4.4 Software and Hardware Requirements

#### 4.4.1 Software Requirements

| Layer | Technology |
|-------|-----------|
| **Front-end** | Streamlit — responsive and user-friendly interface for students and instructors |
| **NLP Libraries** | spaCy, SymSpell, or language_tool_python for grammar correction; Transformers (BERT, T5) from Hugging Face for semantic analysis and summarization |
| **OCR Engine** | Tesseract OCR or a custom-trained deep learning-based OCR model for handwritten text extraction |
| **Back-end** | Python — server-side logic integrating image processing, OCR, and NLP modules |

#### 4.4.2 Hardware Requirements

| Component | Requirement |
|-----------|------------|
| **Processor** | Modern multi-core processor (Intel i5/Ryzen 5 or higher) |
| **Memory (RAM)** | Minimum 8 GB; 16 GB or more recommended for model training |
| **Storage** | At least 256 GB SSD for tools, project files, models, and datasets |
| **GPU (Optional)** | Dedicated GPU (e.g., NVIDIA GTX 1650 or better) for local deep learning training |
| **Operating System** | Windows, Linux, or macOS; development on Ubuntu or Windows 10+ |

---

## Chapter 5 — Methodology

### 5.1 Requirements Gathering

The initial process of developing the Handwritten Text Extraction and Evaluation System is to determine and document the system requirements. This process involves understanding the end-users' needs—students, educators, and administrators—and specifying the primary functionalities like image upload, handwritten text extraction, grammar correction, summarization, and content assessment. The requirements gathering activity is centered on ensuring that the system meets academic objectives, is multi-format image input capable, and provides accurate handwritten content extraction and analysis.

### 5.2 System Design

With requirements well-established, the subsequent step is system design. It entails designing the architecture for smooth interaction among modules like image preprocessing, OCR, NLP-based correction, summarization, and evaluation.

The system adopts a modular design:

- **Frontend:** Streamlit is utilized to create an easy-to-use interface through which users can upload handwritten assignments, see extracted text, summaries, and evaluation results.
- **Backend:** Python for processing core functions such as OCR processing with Tesseract or deep learning models, text correction through NLP libraries, and semantic analysis for evaluation.
- **Data Flow:** Image ➝ Preprocessing ➝ OCR ➝ Text Correction ➝ Summarization ➝ Evaluation ➝ Output Display.

The architecture is scalable, modular, and maintainable for the overall system.

### 5.3 Development

Each module is developed and tested separately prior to the integration during development:

- **Frontend:** UI elements comprise image upload form, results dashboard, and report viewer. It ensures a clean and responsive layout.
- **OCR Module:** Developed with Tesseract OCR or a custom CNN-LSTM model trained from IAM dataset for proper recognition of handwriting words.
- **Text Correction:** Built with language_tool_python or spaCy to fix grammatical mistakes in the extracted text.
- **Summarization:** There are transformer-based models (e.g., T5) for creating short summaries of the content.
- **Evaluation Engine:** Semantic similarity (cosine similarity with Sentence-BERT) is utilized to match the extracted text with anticipated answers and score them.

### 5.4 Testing

Testing is performed thoroughly at every stage:

- **Unit Testing:** Testing of each module (OCR, correction, summarization, evaluation) separately.
- **Integration Testing:** Testing of modules combined to provide smooth data flow.
- **End-to-End Testing:** Entire user scenarios are tested from image upload to final display of evaluation.
- **Cross-Platform Testing:** Tests for compatibility with different screen sizes and operating systems to provide uniform user experience.

### 5.5 Deployment

The system runs on a cloud-based or on-premise server, guaranteeing reliability and scalability. Server-side settings are protected, and adequate data encryption practices are adopted. Role-based access control is applied to limit functionalities by type — student, teacher, admin. Institutional systems integration is managed during deployment.

This approach guarantees a secure, scalable, and educationally effective system for computer-automated handwritten assignment assessment.

---

## Chapter 6 — System Design

The process of creating a system's architecture, parts, modules, interfaces, and data in order to satisfy predetermined specifications is known as system design. It is a key phase in the development process where a solution's master plan is designed to address functional and non-functional requirements. The aim of system design is to take the logical model of a system and convert it into a technical solution that is efficient as well as sustainable. System design encompasses a number of phases, such as architectural design, detailed design, data design, interface design, and so on. It facilitates ensuring all elements of the system function together cohesively and efficiently to achieve the desired objectives.

### 6.1 Flow Chart

The flowchart for handwritten text extraction outlines the systematic stages involved in transforming handwritten content into machine-readable, accurate text.

```
┌─────────────────────────┐
│   Input Handwritten      │
│       Image              │
└───────────┬─────────────┘
            ▼
┌─────────────────────────┐
│    Preprocessing         │
│  (Grayscale, Denoise,    │
│   Thresholding)          │
└───────────┬─────────────┘
            ▼
┌─────────────────────────┐
│    Segmentation          │
│  (Lines, Words via       │
│   Contour Detection)     │
└───────────┬─────────────┘
            ▼
┌─────────────────────────┐
│    OCR Processing        │
│  (Tesseract / Custom     │
│   CNN-LSTM Model)        │
└───────────┬─────────────┘
            ▼
┌─────────────────────────┐
│    Text Correction       │
│  (Grammar & Spelling     │
│   via NLP Libraries)     │
└───────────┬─────────────┘
            ▼
┌─────────────────────────┐
│    Summarization         │
│  (T5 / BART Transformer  │
│   Models)                │
└───────────┬─────────────┘
            ▼
┌─────────────────────────┐
│    Evaluation            │
│  (Semantic Similarity    │
│   Scoring / Keyword      │
│   Matching)              │
└───────────┬─────────────┘
            ▼
┌─────────────────────────┐
│    Output                │
│  (Corrected & Scored     │
│   Text Display)          │
└─────────────────────────┘
```

The process begins with the input of a handwritten image, typically scanned or photographed. This image first undergoes preprocessing, where it's converted to grayscale, denoised, and thresholded to enhance contrast and clarity. These steps are essential to make the handwriting more distinguishable for the next phases.

After preprocessing, the image is passed to the segmentation stage, where the text is broken down into lines and individual words using contour detection or bounding boxes. This segmentation helps isolate distinct writing units, making it easier for OCR models to interpret each part correctly.

Following segmentation, the extracted segments are processed by an OCR (Optical Character Recognition) module, which converts the visual handwriting into digital text. However, OCR often introduces errors due to handwriting variability, so the next stage is text correction using grammar and spelling correction tools (like language_tool_python or other NLP libraries).

If needed, the corrected text is fed into a summarization module, which condenses the content into a concise version using models like T5 or BART. For educational or assessment purposes, the system may include an evaluation phase, comparing the extracted text to a reference using semantic similarity scoring or keyword matching.

The process ends with outputting the final corrected and possibly scored text, completing the end-to-end handwritten text extraction workflow. This structured flow ensures accuracy, readability, and usability of handwritten inputs in digital applications.

---

## Chapter 7 — Detailed Design

### System Architecture

The Assignment Grading System adopts a monolithic architecture powered by Streamlit, designed for rapid prototyping and efficient offline evaluation. The system operates locally or can be hosted on a secure internal server. It integrates multiple AI and NLP modules within a unified script to automate the evaluation of handwritten or typed student assignments. The core modules include:

- **OCR Engine:** Uses Tesseract for text extraction from images (JPG/PNG), PDFs (via pdfplumber), and Word documents (via python-docx).
- **Text Correction:** Employs LanguageTool through the language_tool_python library for grammar and spelling corrections.
- **Summarization:** Leverages HuggingFace's transformers (BART-large-cnn model) for abstractive summarization, combined with cosine similarity clustering for extractive refinement.
- **Evaluation:** Uses TfidfVectorizer and cosine_similarity from scikit-learn to compare student summaries with teacher inputs and assign marks based on similarity.

All modules are orchestrated through a Streamlit interface, which handles file uploads, displays results, and enables teacher interaction.

### User Interface Design

The UI is implemented using Streamlit, providing a clean, single-page interface with a tabbed layout:

- **Student Portal:** Students upload assignment files and view extracted, corrected, and summarized content.
- **Teacher Portal:** Teachers review auto-generated summaries, input their own, and trigger similarity scoring to assign grades.

The design ensures:

- **Responsive Layout:** Auto-adjusts to different screen sizes.
- **Minimalist Aesthetic:** Focused on function and clarity.
- **Interactive Widgets:** For file uploads, text input, and feedback presentation.
- **Real-Time Feedback:** Displaying extraction, correction, and grading outputs dynamically.

### Assignment Content Management

The system supports multi-format input:

- Image formats: `.jpg`, `.jpeg`, `.png`
- Documents: `.pdf`, `.docx`

Students can upload files directly via the UI. Once uploaded:

1. **Text Extraction** is performed using Tesseract, PDFPlumber, or python-docx.
2. **Correction** is applied using LanguageTool.
3. **Summarization** is performed in two stages: abstractive (via Transformers) and extractive (via cosine similarity).
4. **Result Preview** shows extracted, corrected, and summarized content.

No external database is required, ensuring full local data processing for privacy-sensitive environments.

### Role-Based Interaction

While the system does not implement formal user authentication, it logically separates user roles via tabbed portals:

- **Students:** Upload documents and receive feedback on extracted and summarized content.
- **Teachers:** Input expected summaries, compare with student output, and assign marks.

Each tab manages its own state using `st.session_state`, maintaining user context across interactions.

### Automated Grading and Evaluation

The evaluation logic follows a semantic approach:

- **TF-IDF Vectors** are generated for both student and teacher summaries.
- **Cosine Similarity** is computed to measure semantic overlap.
- **Marks Assignment** is rule-based:
  - ≥85% similarity → **5 marks**
  - 55–84% similarity → **3 marks**
  - <55% similarity → **1 mark**

This makes grading transparent and consistent.

---

## Chapter 8 — System Implementation

### Stack Selection

| Layer | Technology |
|-------|-----------|
| **Frontend** | Streamlit — rapid UI development and deployment |
| **Backend** | Python — integrating multiple text-processing modules |
| **OCR** | Tesseract — extract handwritten text from uploaded images |
| **Text Analysis** | language_tool_python for grammar/spelling correction; HuggingFace Transformers (T5 model) for summarization; spaCy and cosine similarity for semantic evaluation |

### Project Setup

- Installed all necessary Python libraries for OCR, NLP, and text summarization.
- Configured Sequelize for future-proof database management (if backend database is extended).
- Structured the project into frontend and backend directories for modularity.
- Integrated environment variables to securely handle sensitive credentials like API keys.

### User Interface Creation

- Designed a clean and interactive UI using Streamlit.
- Developed key components:
  - Upload form for student submissions
  - Result viewer showing corrected text, summarized content, and assigned marks
- Ensured responsiveness and support for cross-device compatibility.

### Backend Integration

Implemented seamless workflow:

- **Image Upload:** Users can submit handwritten content as images.
- **OCR Processing:** Images are processed through Tesseract to extract raw text.
- **Text Correction & Summarization:** Handled by invoking Python modules via subprocesses.
- Results are returned and displayed through the frontend in real time.

### Handwritten Content Management

- Users upload handwritten answers as image files.
- Extracted text is passed through:
  - **Evaluator:** Compares with reference answer
  - **Summarizer:** Condenses content
  - **Grammar Checker:** Improves linguistic quality
- Defined role-based responsibilities:
  - **Student:** Uploads and views results
  - **Instructor:** Uploads model/reference answers
  - **Admin:** Reviews and manages users and evaluation results

### Testing and Quality Assurance

- **Unit Testing:** Verified functionality of image upload and OCR pipelines.
- **Integration Testing:** Assured smooth communication between OCR output and text-processing modules.
- **User Acceptance Testing (UAT):** Conducted with real users to validate UI intuitiveness and complete pipeline accuracy.

### Continuous Improvement and Maintenance

- Continuously refining:
  - OCR Accuracy, summarization quality, and evaluation scoring logic
  - UI/UX enhancements based on user feedback
- Implemented logging mechanisms and performance monitoring for prompt detection and resolution of issues during runtime.

### 8.1 Screenshots

> **Fig 8.1.1** — Student Assignment Uploading Page
>
> **Fig 8.1.2** — Assignment Text Extracted Image
>
> **Fig 8.1.3** — Corrected Text and Student Assignment Summary
>
> **Fig 8.1.4** — Teacher's Summary Uploading Page
>
> **Fig 8.1.5** — Comparison Results
>
> **Fig 8.1.6** — Detailed Text Display

---

## Chapter 9 — System Testing

### Testing Types

- **Unit Testing:** Perform unit tests for individual components and scripts used in OCR, text correction, summarization, and assessment. Individual Python modules (OCR, grammar correction, etc.) are tested in isolation to verify correctness of output and logic. Backend API endpoints that integrate the frontend with Python scripts are tested using Postman.

- **Integration Testing:** Integrate testing to ensure smooth communication among frontend, backend, and Python-based text processing scripts. Verify that data flows correctly from image upload → OCR → text correction → evaluation → result display and interacts with the database.

- **User Interface (UI) Testing:** Verify the frontend interface developed using Streamlit for proper layout, responsiveness, and component rendering. Test across various devices and screen sizes to provide a consistent and natural user experience.

- **Functional Testing:** Test major functionalities like image upload, text extraction, grammar correction, summarization, score representation, and user authentication. Ensure that all workflows function in line with system requirements and user roles (e.g., students posting answers, admins seeing results).

- **Performance Testing:** Benchmark system performance under different loads, e.g., multiple image uploads or multiple concurrent users. Test response time for OCR and NLP actions, check memory consumption, and make sure backend processing is stable even under heavy loads.

- **User Acceptance Testing (UAT):** Involve real users (students and staff) to try out the system using actual handwritten responses. Get feedback on accuracy, response clarity, and usability. Apply their feedback to enhance the UI, response format, and processing algorithm for enhanced user satisfaction.

### 9.1 Test Cases

#### 9.1.1 Student Portal Tab Test Cases

| Test Description | Expected Output | Result |
|-----------------|-----------------|--------|
| Verify that a file can be uploaded successfully (e.g., img3.jpeg) | Uploaded file name and size are displayed (e.g., img3.jpeg, 0.9MB) | ✅ Successful |
| Verify that supported file formats are processed correctly | System accepts the file and proceeds with analysis | ✅ Successful |
| Verify error-free OCR processing for handwritten content | OCR processing successfully extracts and corrects handwritten text | ✅ Successful |
| Verify file removal/cancel upload icon functionality (X icon) | Clicking the X icon removes the uploaded file from the UI | ✅ Successful |
| Verify that "Predicted handwritten text using custom model" label appears after upload | A blue notification bar is shown indicating model usage | ✅ Successful |
| Verify that the "Student Portal" tab is selected by default when the page loads | "Student Portal" tab is highlighted or underlined | ✅ Successful |

#### 9.1.2 Teacher Portal Tab Test Cases

| Test Description | Expected Output | Result |
|-----------------|-----------------|--------|
| Verify that the "Teacher Portal" tab is visible and clickable | Clicking it should navigate to the Teacher Portal page | ✅ Successful |
| Verify drag and drop file area is present | Upload area allows drag and drop of files | ✅ Successful |
| Verify upload via file browser works | Clicking "Browse files" opens file explorer | ✅ Successful |
| Verify upload supports allowed file types | Only pdf, docx, jpg, jpeg, png files are accepted | ✅ Successful |
| Verify file size restriction | Files over 200MB are rejected with an error message | ✅ Successful |
| Verify error message is displayed for unsupported file types | Appropriate message is shown if unsupported file is uploaded | ✅ Successful |
| Verify multiple file upload is restricted (if applicable) | Only one file is accepted at a time | ✅ Successful |
| Verify the page UI is responsive | Upload area and text adapt correctly to different screen sizes | ✅ Successful |
| Verify the presence of a summary input text area | A large input box is visible with placeholder text: "Enter your summary for the assignment here" | ✅ Successful |
| Verify text is entered in the summary input field | Text appears in the input box and can be edited | ✅ Successful |

#### 9.1.3 Output Test Cases

| Test Description | Expected Output | Result |
|-----------------|-----------------|--------|
| Verify that a file can be uploaded successfully (e.g., img3.jpeg) | Uploaded file name and size are displayed (e.g., img3.jpeg, 0.9MB) | ✅ Successful |
| Verify that supported file formats are processed correctly | System accepts .jpeg file and proceeds with analysis | ✅ Successful |
| Verify display of predicted handwritten text block | Predicted handwritten text section is shown with the content extracted | ✅ Successful |
| Verify display of "Extracted Text" section | Extracted text is displayed clearly in a separate section | ✅ Successful |
| Verify display of "Corrected Text" section | Corrected text is shown separately, maintaining format and corrections | ✅ Successful |
| Verify display of "Student Summary" section | Summary content is extracted and displayed under "Student Summary" | ✅ Successful |
| Verify error-free OCR processing for handwritten content | OCR processing successfully extracts and corrects handwritten text | ✅ Successful |
| Verify file removal/cancel upload icon functionality (X icon) | Clicking the X icon removes the uploaded file from the UI | ✅ Successful |
| Verify that "Predicted handwritten text using custom model" label appears after upload | A blue notification bar is shown indicating model usage | ✅ Successful |

---

## Chapter 10 — Results and Analysis

- **Functionality:** The Handwritten Text Extraction System effectively carries out its primary functions, such as image preprocessing, OCR-based text extraction, grammar correction, summarization, and content assessment. The pipeline inclusion of all modules (OCR, NLP, scoring) works well, allowing end-to-end automated processing of handwriting inputs.

- **User Experience:** Usability testing validates that the platform has a clean and easy interface for uploading handwritten responses and observing processed results. User feedback pointed to ease of use and result clarity, which resulted in minor UI adjustments for improved interaction.

- **Performance:** Performance testing indicates that the system is efficient for handling small to medium-sized batches of images, providing fast response times for OCR as well as NLP processing. Resizing and grayscale conversion optimization techniques reduce processing time without compromising accuracy.

- **Security:** Essential security controls, such as input sanitization and secure image file handling, have been put in place. The system stores sensitive information (e.g., evaluation scores and student information) securely in PostgreSQL with access controls.

- **Compatibility:** Compatibility checks ensure the system functions across prominent web browsers and screen sizes. The frontend is responsive and adjusts suitably to desktop and mobile settings.

- **User Acceptance:** User Acceptance Testing (UAT) was performed with real teachers and students utilizing genuine handwritten test samples. Feedback regarding the utility of automated grammar checking and content assessment was positive, with recommendations for improvement.

- **Analysis and Improvements:** Test results and end-user feedback were analyzed to determine areas for improvement, including improving OCR accuracy for bad handwriting and broadening coverage for grammar correction. Future releases will introduce enhanced training data, broader language support, and more detailed feedback visualization to further support education use cases.

### Training Accuracy vs Validation Accuracy

> **Fig 10.1** — Training Accuracy vs Testing Accuracy

### Rouge Score

> **Fig 10.2** — Rouge Score

---

## Chapter 11 — Conclusion

The Handwritten Text Extraction and Evaluation System is a tremendous breakthrough in the science of document digitization and educational automation. Created to transform handwritten inputs into digital text, the system provides a robust, end-to-end solution that not only extracts text via OCR but also grammatically corrects it, summarizes it, and assesses semantic relevance—thereby duplicating critical elements of human review and evaluation.

Through the utilization of contemporary technologies like OpenCV for image preprocessing, Tesseract OCR for optical character recognition, NLP models for summarization and grammar checking, and cosine similarity for testing, the system can provide high accuracy, automation, and scalability. The collection of these modules in a single pipeline improves operational efficiency and minimizes human effort in examining handwritten submissions, especially in academic and institutional settings.

The architecture is extensible and flexible, future-proofing to include the addition of support for other languages, cursive script, and contextual evaluations. Focus on usability guarantees that students and examiners can easily interact with the system through a clean, responsive interface, while backend stability guarantees secure data handling.

In conclusion, "Semantic Analysis of Document" demonstrates that combining AI-driven text recognition with semantic evaluation can significantly improve the quality, speed, and fairness of assignment assessment. It lays a strong foundation for future innovations in EdTech and intelligent document processing.

---

## Chapter 12 — Future Enhancement

- **Multi-Language Support:** Extend OCR and NLP capabilities to support regional languages and scripts beyond English.
- **Cursive Handwriting Recognition:** Train specialized deep learning models to handle cursive and connected handwriting styles with higher accuracy.
- **Plagiarism Detection:** Integrate plagiarism checking tools to compare submissions against a database of known content.
- **Advanced Feedback:** Use LLMs (Large Language Models) to generate detailed, personalized feedback on student writing quality, coherence, and argumentation.
- **LMS Integration:** Build APIs for seamless integration with popular Learning Management Systems (Moodle, Google Classroom, Canvas).
- **Mobile Application:** Develop a companion mobile app allowing students to photograph and submit assignments directly from their phones.
- **Real-Time Collaboration:** Enable teachers to annotate and provide inline comments on extracted text in real time.
- **Voice-Based Feedback:** Convert evaluation results into audio feedback using text-to-speech for accessibility.
- **Dashboard Analytics:** Implement advanced analytics dashboards for tracking class-wide performance trends, common errors, and improvement trajectories over time.

---

## Bibliography

[1] Tüselmann, O., & Fink, G. A. — Neural models for processing handwritten document images.

[2] Maulud, D. H., et al. — Evolution of semantic analysis in natural language processing.

[3] Mejia, C., et al. — Semantic relationships through citation networks and topic modeling.

[4] Hassani, H., et al. — Nonnegative matrix factorization with latent semantic analysis.

[5] Verma, S. — S2 Chunking: Hybrid segmentation integrating spatial and semantic analysis.

[6] Rahayuningsih — Semantic analysis in legal documents.

[7] Istama, et al. — Semantic techniques for metaphor analysis in lyrics.

[8] Adjabi — Semantic similarity using word embeddings for anomalous document detection.

[9] Shaushenova, et al. — Machine learning techniques for keyword coverage optimization.

[10] Qi, et al. — Comparative analysis of LSA and correspondence analysis on document-term matrices.

[11] Nair, et al. — Clustering research documents with semantic analysis and keyword extraction.

[12] Onah, et al. — LSA with LDA topic modeling for automatic summarization.

[13] Rajalakshmi, et al. — LSA-based techniques for news article summarization.

[14] Tanfouri, R., & Jarray, F. — Hybrid summarization integrating genetic algorithms with LSA.

[15] Litaina, et al. — Large language models for semantic analysis in the legal domain.

---

## Tech Stack

| Technology | Purpose |
|-----------|---------|
| Python | Core programming language |
| Streamlit | Frontend web interface |
| Tesseract OCR | Handwritten text extraction |
| OpenCV | Image preprocessing |
| language_tool_python | Grammar and spelling correction |
| HuggingFace Transformers | Text summarization (BART/T5) |
| scikit-learn | TF-IDF vectorization and cosine similarity |
| spaCy | NLP processing |
| pdfplumber | PDF text extraction |
| python-docx | DOCX text extraction |

---

## Author

**Abhin** — *Semantic Analysis of Document: Intelligent Handwritten Text Extraction and Evaluation System*
