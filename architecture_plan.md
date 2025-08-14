# Architecture Plan for Docker-LLM Application Enhancement

## Overview
This document outlines the architectural changes required for the Docker-LLM application. The enhancements include:
1. Version specification following SWE principles
2. Keyboard support for submitting prompts (Enter key)
3. Dynamic LLM selection through UI with external configuration

## Current System Analysis

### Components
1. **Frontend (index.html)**
   - Simple UI with text area for prompts
   - Submit button for sending requests
   - Response display area
   - Basic error handling

2. **Backend (serverapp.py)**
   - Flask server with two routes:
     - `/` serves the frontend
     - `/api/chat` proxies requests to Docker Model Runner
   - Hardcoded LLM model selection
   - Communication with Docker Model Runner on localhost:12434

3. **Utility (count_files.py)**
   - Standalone script for counting files in a directory
   - Not directly related to the main application

## Proposed Enhancements

### 1. Version Specification
- Add version information to both frontend and backend
- Implement version tracking following SWE principles
- Display version in UI footer
- Add API endpoint to retrieve backend version

### 2. Keyboard Support for Prompt Submission
- Modify frontend to capture Enter key events
- Allow submission with Enter key (without Shift/Ctrl)
- Keep existing Submit button functionality
- Provide visual feedback when Enter submission is enabled

### 3. Dynamic LLM Selection
- Create external configuration file for LLM models
- Modify backend to read model configuration from file
- Add UI component for LLM selection
- Implement model selection persistence
- Update proxy to use selected model

## Technical Implementation Plan

### Frontend Changes (index.html)
1. Add version display in footer
2. Implement Enter key event listener for prompt submission
3. Add dropdown/select component for LLM selection
4. Modify JavaScript to send selected model with prompt requests
5. Add visual indicators for current selections

### Backend Changes (serverapp.py)
1. Create external model configuration file (models.json)
2. Add function to read model configuration
3. Modify `/api/chat` endpoint to accept model parameter
4. Update proxy logic to use dynamically selected model
5. Add `/api/version` endpoint to return application version
6. Add error handling for invalid model selections

### Configuration File (models.json)
1. JSON format for model definitions
2. Include model name and any specific parameters
3. Mark default model
4. Include both active and inactive models from current implementation

### Data Flow
```mermaid
graph TD
    A[User Interface] --> B{Action}
    B --> C[Enter Key Press]
    B --> D[Submit Button Click]
    B --> E[Model Selection]
    C --> F[Send Prompt + Model]
    D --> F
    E --> G[Update Selected Model]
    F --> H[Flask Backend]
    G --> H
    H --> I[Read Model Config]
    I --> J[Proxy to Docker Model Runner]
    J --> K[LLM Response]
    K --> L[Display in UI]
```

## File Structure Changes
```
Docker-LLM/
├── serverapp.py      # Modified Flask application
├── index.html        # Modified frontend UI
├── models.json       # New model configuration file
├── count_files.py    # Unchanged utility script
└── architecture_plan.md  # This document
```

## API Endpoints
1. `GET /` - Serve frontend UI
2. `POST /api/chat` - Proxy chat requests to Docker Model Runner
3. `GET /api/version` - Return application version information
4. `GET /api/models` - Return available models list

## Error Handling
1. Invalid model selection
2. Failed communication with Docker Model Runner
3. Missing configuration file
4. Invalid JSON in configuration file

## Testing Considerations
1. Enter key submission with various key combinations
2. Model selection persistence
3. Configuration file loading and parsing
4. Backend communication with different models
5. Error scenarios and user feedback

## Deployment Considerations
1. Ensure models.json is deployed with application
2. Maintain backward compatibility where possible
3. Document configuration file format
4. Update README with new features

## Future Extensibility
1. Add model-specific parameters in configuration
2. Implement model grouping/categories
3. Add user preferences storage
4. Support for model-specific prompt templates