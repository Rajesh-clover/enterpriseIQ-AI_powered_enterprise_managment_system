# EnterpriseIQ-AI_powered_enterprise_managment_system


Structure for Project:-

enterprise-iq/
│
├── backend/
│   │
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   │
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   ├── dependencies.py
│   │   │   └── exceptions.py
│   │   │
│   │   ├── database/
│   │   │   ├── __init__.py
│   │   │   ├── connection.py
│   │   │   ├── base.py
│   │   │   └── session.py
│   │   │
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── department.py
│   │   │   ├── document.py
│   │   │   ├── document_chunk.py
│   │   │   ├── conversation.py
│   │   │   ├── message.py
│   │   │   └── feedback.py
│   │   │
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── department.py
│   │   │   ├── document.py
│   │   │   ├── chat.py
│   │   │   ├── conversation.py
│   │   │   ├── feedback.py
│   │   │   └── common.py
│   │   │
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── v1/
│   │   │       ├── __init__.py
│   │   │       ├── router.py
│   │   │       │
│   │   │       ├── endpoints/
│   │   │       │   ├── __init__.py
│   │   │       │   ├── auth.py
│   │   │       │   ├── users.py
│   │   │       │   ├── departments.py
│   │   │       │   ├── documents.py
│   │   │       │   ├── chat.py
│   │   │       │   ├── conversations.py
│   │   │       │   └── feedback.py
│   │   │
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── auth_service.py
│   │   │   ├── user_service.py
│   │   │   ├── department_service.py
│   │   │   ├── document_service.py
│   │   │   ├── conversation_service.py
│   │   │   └── feedback_service.py
│   │   │
│   │   ├── repositories/
│   │   │   ├── __init__.py
│   │   │   ├── user_repository.py
│   │   │   ├── department_repository.py
│   │   │   ├── document_repository.py
│   │   │   ├── conversation_repository.py
│   │   │   └── feedback_repository.pyenterpriseIQ-AI_powered_enterprise_managment_system
│   │   │
│   │   ├── ingestion/
│   │   │   ├── __init__.py
│   │   │   ├── file_validator.py
│   │   │   ├── document_loader.py
│   │   │   ├── text_extractor.py
│   │   │   ├── text_cleaner.py
│   │   │   ├── chunker.py
│   │   │   ├── embedding_generator.py
│   │   │   └── ingestion_pipeline.py
│   │   │
│   │   ├── rag/
│   │   │   ├── __init__.py
│   │   │   ├── query_processor.py
│   │   │   ├── query_rewriter.py
│   │   │   ├── retriever.py
│   │   │   ├── hybrid_search.py
│   │   │   ├── reranker.py
│   │   │   ├── prompt_templates.py
│   │   │   ├── llm_service.py
│   │   │   ├── answer_generator.py
│   │   │   ├── source_formatter.py
│   │   │   └── rag_pipeline.py
│   │   │
│   │   ├── vectorstore/
│   │   │   ├── __init__.py
│   │   │   ├── qdrant_client.py
│   │   │   ├── collection_manager.py
│   │   │   ├── vector_repository.py
│   │   │   └── filters.py
│   │   │
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── file_utils.py
│   │       ├── date_utils.py
│   │       └── response_utils.py
│   │
│   ├── migrations/
│   │
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── test_auth.py
│   │   ├── test_users.py
│   │   ├── test_departments.py
│   │   ├── test_documents.py
│   │   ├── test_ingestion.py
│   │   ├── test_embeddings.py
│   │   ├── test_retrieval.py
│   │   ├── test_chat.py
│   │   └── test_feedback.py
│   │
│   ├── uploads/
│   │
│   ├── .env
│   ├── .env.example
│   ├── .gitignore
│   ├── pyproject.toml
│   ├── alembic.ini
│   └── README.md
│
├── frontend/
│   │
│   ├── public/
│   │
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx
│   │   ├── index.css
│   │   │
│   │   ├── assets/
│   │   │
│   │   ├── components/
│   │   │   ├── common/
│   │   │   │   ├── Navbar.jsx
│   │   │   │   ├── Sidebar.jsx
│   │   │   │   ├── Loader.jsx
│   │   │   │   ├── Modal.jsx
│   │   │   │   └── ProtectedRoute.jsx
│   │   │   │
│   │   │   ├── documents/
│   │   │   │   ├── DocumentUpload.jsx
│   │   │   │   ├── DocumentList.jsx
│   │   │   │   ├── DocumentCard.jsx
│   │   │   │   └── DocumentStatus.jsx
│   │   │   │
│   │   │   ├── chat/
│   │   │   │   ├── ChatWindow.jsx
│   │   │   │   ├── ChatMessage.jsx
│   │   │   │   ├── ChatInput.jsx
│   │   │   │   ├── SourceReferences.jsx
│   │   │   │   └── FeedbackButtons.jsx
│   │   │   │
│   │   │   └── dashboard/
│   │   │       ├── StatsCard.jsx
│   │   │       └── ActivityTable.jsx
│   │   │
│   │   ├── pages/
│   │   │   ├── Login.jsx
│   │   │   ├── Register.jsx
│   │   │   ├── EmployeeDashboard.jsx
│   │   │   ├── AdminDashboard.jsx
│   │   │   ├── DocumentManagement.jsx
│   │   │   ├── AIKnowledgeAssistant.jsx
│   │   │   ├── UserManagement.jsx
│   │   │   ├── DepartmentManagement.jsx
│   │   │   ├── ConversationHistory.jsx
│   │   │   └── Profile.jsx
│   │   │
│   │   ├── services/
│   │   │   ├── api.js
│   │   │   ├── authService.js
│   │   │   ├── documentService.js
│   │   │   ├── chatService.js
│   │   │   ├── userService.js
│   │   │   ├── departmentService.js
│   │   │   └── feedbackService.js
│   │   │
│   │   ├── context/
│   │   │   ├── AuthContext.jsx
│   │   │   └── ChatContext.jsx
│   │   │
│   │   ├── hooks/
│   │   │   ├── useAuth.js
│   │   │   └── useChat.js
│   │   │
│   │   ├── routes/
│   │   │   └── AppRoutes.jsx
│   │   │
│   │   └── utils/
│   │       ├── constants.js
│   │       └── formatters.js
│   │
│   ├── .env.example
│   ├── .gitignore
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
│
├── docs/
│   ├── BRD.pdf
│   ├── SYSTEM_ARCHITECTURE.md
│   ├── DATABASE_SCHEMA.md
│   ├── API_DOCUMENTATION.md
│   ├── RAG_WORKFLOW.md
│   └── GITHUB_WORKFLOW.md
│
├── docker/
│   ├── backend.Dockerfile
│   └── frontend.Dockerfile
│
├── docker-compose.yml
├── .gitignore
└── README.md
