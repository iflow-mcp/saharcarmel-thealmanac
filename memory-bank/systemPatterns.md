# System Patterns

## Architecture Overview

TheAlmanac follows a modular architecture with clear separation of concerns:

```mermaid
flowchart TD
    LLM[LLM with Tool Calling] --> MCP[MCP Interface]
    MCP --> DM[Documentation Manager]
    DM --> CR[Custom Crawler]
    DM --> DB[SQLite/Vector DB]
    DM --> IR[Intelligence Retriever]
    CR --> EX[External Documentation Sites]
    IR --> DB
```

## Key Components

### MCP Interface
- Implements Model Context Protocol specification
- Provides tools that LLMs can call to request documentation
- Handles communication between LLM and documentation system
- Registers capabilities with the LLM

### Documentation Manager
- Central orchestrator for documentation operations
- Routes requests between crawler, storage, and retrieval components
- Manages workflow for fetching, storing, and retrieving documentation

### Custom Crawler
- Responsible for retrieving documentation from various sources
- Adapts the existing markdownCLICrawler code for our purposes
- Leverages crawl4ai for efficient web crawling
- Uses AsyncWebCrawler for asynchronous processing
- Implements content filtering to remove navigation elements and other clutter
- Converts HTML content to clean Markdown format
- Respects website policies with rate limiting

### Storage System
- Initially implements SQLite database for documentation storage
- Designed for migration path to vector database
- Implements efficient indexing for quick retrieval
- Manages local storage with option for remote server connection

### Intelligence Retriever
- Processes LLM documentation requests
- Determines the most relevant documentation sections
- Initially uses basic matching algorithms
- Will later incorporate RAG or other LLM techniques

## Design Patterns

### Repository Pattern
- Used for abstracting database implementations
- Enables future migration from SQLite to vector database
- Provides consistent interface regardless of storage backend

### Strategy Pattern
- Applied to intelligence retrieval implementations
- Allows seamless transition from naive to advanced approaches
- Supports pluggable retrieval strategies

### Factory Pattern
- Creates appropriate crawlers for different documentation sources
- Handles varying documentation formats and site structures

### Command Pattern
- Encapsulates documentation requests into command objects
- Standardizes how documentation is requested through MCP

## Data Flow

### Documentation Acquisition Flow
```mermaid
sequenceDiagram
    LLM->>MCPInterface: Request documentation
    MCPInterface->>DocumentationManager: Process request
    DocumentationManager->>Storage: Check if exists
    alt Documentation exists
        Storage->>DocumentationManager: Return status
    else Documentation missing
        DocumentationManager->>CustomCrawler: Fetch documentation
        CustomCrawler->>ExternalSite: Request content
        ExternalSite->>CustomCrawler: Return content
        CustomCrawler->>DocumentationManager: Return content
        DocumentationManager->>Storage: Store content
    end
    DocumentationManager->>IntelligenceRetriever: Find relevant sections
    IntelligenceRetriever->>Storage: Query documentation
    Storage->>IntelligenceRetriever: Return documentation
    IntelligenceRetriever->>DocumentationManager: Return relevant sections
    DocumentationManager->>MCPInterface: Return documentation
    MCPInterface->>LLM: Provide documentation context
```

## Reuse of Existing Crawler Code

We'll leverage the existing markdownCLICrawler code with minimal adaptation:

```mermaid
flowchart TD
    subgraph ExistingCrawler[Existing Crawler Code]
        AsyncWebCrawler --> DefaultMarkdownGenerator
        DefaultMarkdownGenerator --> PruningContentFilter
    end
    
    subgraph OurSystem[TheAlmanac]
        CrawlerAdapter --> ExistingCrawler
        CrawlerAdapter --> StorageAdapter
        StorageAdapter --> SQLite[(SQLite DB)]
    end
```

Key aspects of code reuse:
- Reuse `crawl_documentation` function with adaptation for our storage system
- Leverage the content filtering and Markdown generation functionality
- Adapt the URL processing and rate limiting to our needs
- Keep the robustness of the existing crawler while integrating with our system

## Component Relationships

- **MCP Interface** serves as the bridge between LLMs and TheAlmanac system
- **Documentation Manager** orchestrates all operations as the central hub
- **Custom Crawler** feeds the **Storage System** with new documentation content
- **Intelligence Retriever** works with **Storage System** to find relevant documentation
- **Storage System** abstracts the details of the database implementation (SQLite initially, vector DB later)

## Technical Decisions

- Python-based implementation for all components
- SQLite as initial storage with clear migration path to vector database
- Reuse of existing markdownCLICrawler code for efficiency and reliability
- Modular design to allow component replacement as the system evolves
- Clear interfaces between modules to minimize coupling
- Incremental intelligence enhancement path from naive to advanced