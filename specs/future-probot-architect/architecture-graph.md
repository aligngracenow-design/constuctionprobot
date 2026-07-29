graph TD
    subgraph ProBot_Platform["ProBot Platform (Now — :3100)"]
        Blueprint["Blueprint Wizard<br/>34 questions, 8 waste categories"]
        ProposalEngine["Proposal Engine<br/>22-page GTB proposals"]
        BidComparison["Bid Comparison<br/>69 subs, true cost, anomalies"]
        CEOBrief["CEO Brief<br/>10-sec morning view"]
        BrainChat["AI Brain Chat<br/>reads live data"]
        TelegramBot["Telegram Bot<br/>text/voice commands"]
        PlanReader["Plan Reader (NEW)<br/>PDF → quantities → budget"]
    end

    subgraph ProBot_Architect["ProBot Architect (Future — :8770)"]
        Upload["Upload IFC/DXF/DWG/PDF"]
        Parse["CAD Parser<br/>IfcOpenShell + ezdxf"]
        OCR["PaddleOCR<br/>text + dimensions"]
        CodeCheck["Code Checker<br/>200+ IBC/IRC/ADA rules"]
        ClashDetect["Clash Detector<br/>Shapely geometry"]
        AIVision["GPT-4V<br/>plan reading"]
        Report["Report Generator<br/>PDF + RFI export"]
        ArchDB["SQLite<br/>projects, elements, issues"]
    end

    subgraph BuilderTrend["BuilderTrend API"]
        BTJobs["Active Jobs"]
        BTSched["Schedules"]
        BTBudget["Budgets"]
    end

    subgraph AgentBuilder["Agent Automation Builder"]
        WasteRanking["Waste Ranking<br/>from Blueprint"]
        Deploy["1-Click Deploy<br/>feature activation"]
        BeforeAfter["Before/After<br/>hours tracking"]
    end

    %% ProBot internal flow
    Blueprint -->|saves results to server| WasteRanking
    WasteRanking -->|shows categories| Deploy
    Deploy -->|activates features| ProposalEngine
    Deploy -->|activates features| BidComparison
    Deploy -->|activates features| CEOBrief
    Deploy -->|registers commands| TelegramBot

    %% Plan Reader ties to existing
    PlanReader -->|extracts quantities| ProposalEngine
    PlanReader -->|CSI breakdown| BidComparison
    PlanReader -->|flags| CEOBrief
    PlanReader -->|answer questions| BrainChat

    %% BuilderTrend ties
    BuilderTrend -->|real jobs| CEOBrief
    BuilderTrend -->|real schedules| TelegramBot
    BuilderTrend -->|real budgets| BidComparison

    %% Before/After ties
    BuilderTrend -->|actual hours| BeforeAfter
    BeforeAfter -->|shows ROI| CEOBrief

    %% Telegram delivery
    TelegramBot -->|push daily brief| CEOBrief
    TelegramBot -->|find subs| BidComparison
    TelegramBot -->|answer questions| BrainChat

    %% Brain Chat reads all data
    BrainChat -.->|reads proposals| ProposalEngine
    BrainChat -.->|reads bids| BidComparison
    BrainChat -.->|reads subs| BidComparison

    %% Future: ProBot Architect (separate)
    Upload --> Parse
    Parse --> OCR
    Parse --> CodeCheck
    Parse --> ClashDetect
    OCR --> AIVision
    CodeCheck --> AIVision
    ClashDetect --> AIVision
    AIVision --> Report
    Report --> ArchDB

    %% Future: Architect feeds back to ProBot
    Report -.->|quantities to proposal| ProposalEngine
    Report -.->|issues to CEO brief| CEOBrief

    %% Styling
    classDef current fill:#0a5c30,stroke:#34d399,color:#fff
    classDef future fill:#1e1b4b,stroke:#a78bfa,color:#fff
    classDef external fill:#78350f,stroke:#fbbf24,color:#fff
    classDef builder fill:#0f172a,stroke:#22d3ee,color:#fff

    class Blueprint,ProposalEngine,BidComparison,CEOBrief,BrainChat,TelegramBot,PlanReader current
    class Upload,Parse,OCR,CodeCheck,ClashDetect,AIVision,Report,ArchDB future
    class BTJobs,BTSched,BTBudget external
    class WasteRanking,Deploy,BeforeAfter builder