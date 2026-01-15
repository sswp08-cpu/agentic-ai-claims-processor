'use client';

import React, { useEffect, useRef, useState } from 'react';
import mermaid from 'mermaid';

interface AgentGraphProps {
    activeNode: string | null;
}

const AgentGraph: React.FC<AgentGraphProps> = ({ activeNode }) => {
    const chartRef = useRef<HTMLDivElement>(null);
    const [svg, setSvg] = useState<string>('');

    // Graph Definition
    // We use a class 'active' to style the current node.
    // The graph definition is effectively static, but we regenerate the styles dynamically.

    useEffect(() => {
        mermaid.initialize({
            startOnLoad: false,
            theme: 'base',
            themeVariables: {
                primaryColor: '#fff7ed', // orange-50
                primaryTextColor: '#c2410c', // orange-700
                primaryBorderColor: '#f97316', // orange-500
                lineColor: '#fb923c', // orange-400
                secondaryColor: '#ffedd5',
                tertiaryColor: '#fff',
            }
        });
    }, []);

    useEffect(() => {
        const renderGraph = async () => {
            // Define styles for normal vs active nodes
            const graphDefinition = `
        graph LR
            start((Start)) --> intake[Intake Request]
            intake --> check{Fraud Check}
            check -- "Passed" --> evidence[Evidence Analysis]
            check -- "High Risk" --> denied((Denied))
            evidence --> check_ev{Missing Info?}
            check_ev -- "Yes" --> outreach[Provider Outreach]
            check_ev -- "No" --> adjudication[Adjudication]
            outreach --> adjudication
            adjudication --> end_node((End))

            %% Styling
            classDef default fill:#fff7ed,stroke:#f97316,stroke-width:2px,color:#9a3412;
            classDef active fill:#f97316,stroke:#c2410c,stroke-width:4px,color:#ffffff,font-weight:bold;
            classDef denied fill:#fee2e2,stroke:#ef4444,stroke-width:2px,color:#991b1b;
            classDef end_node fill:#ecfccb,stroke:#84cc16,stroke-width:2px,color:#3f6212;

            %% Apply Active Class based on props
            ${activeNode === 'intake' ? 'class intake active;' : ''}
            ${activeNode === 'fraud_check' ? 'class check active;' : ''}
            ${activeNode === 'evidence_analyzer' ? 'class evidence active;' : ''}
            ${activeNode === 'outreach' ? 'class outreach active;' : ''}
            ${activeNode === 'adjudication' ? 'class adjudication active;' : ''}
            ${activeNode === 'denied' ? 'class denied active;' : ''}
      `;

            try {
                const { svg } = await mermaid.render(`mermaid-${Date.now()}`, graphDefinition);
                setSvg(svg);
            } catch (e) {
                console.error("Mermaid failed to render", e);
            }
        };

        renderGraph();
    }, [activeNode]);

    return (
        <div
            className="w-full h-full flex items-center justify-center overflow-hidden"
            ref={chartRef}
            dangerouslySetInnerHTML={{ __html: svg }}
        />
    );
};

export default AgentGraph;
