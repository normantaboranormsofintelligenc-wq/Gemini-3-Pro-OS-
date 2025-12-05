import { VertexAI, GenerativeModel } from '@google-cloud/vertexai';

import { GeminiResponse, GeminiAgentConfig, ToolCall } from '../types';

import logger from '../utils/logger';

import config from '../config';



/**

 * Wrapper for Gemini 3 Pro integration with tool use and agentic capabilities

 */

export class GeminiService {

  private vertexAI: VertexAI;

  private models: Map<number, GenerativeModel> = new Map();



  constructor() {

    this.vertexAI = new VertexAI({

      project: config.projectId,

      location: config.region,

    });



    logger.info(`Initialized Gemini service with project: ${config.projectId}`);

  }



  /**

   * Initialize a Gemini agent for a specific cognitive agent

   */

  public async initializeAgent(agentConfig: GeminiAgentConfig): Promise<void> {

    const model = this.vertexAI.getGenerativeModel({

      model: agentConfig.model,

    });



    this.models.set(agentConfig.agentId, model);



    logger.info(`Initialized Gemini agent ${agentConfig.agentId} (${agentConfig.model})`);

  }



  /**

   * Call Gemini for a specific agent with tool use

   */

  public async callAgent(

    agentId: number,

    prompt: string,

    tools: any[] = [],

    context: Record<string, unknown> = {},

  ): Promise<GeminiResponse> {

    const model = this.models.get(agentId);



    if (!model) {

      throw new Error(`No Gemini model initialized for agent ${agentId}`);

    }



    const systemInstruction = this.buildSystemPrompt(agentId);



    const request = {

      contents: [

        {

          role: 'user',

          parts: [

            {

              text: prompt,

            },

          ],

        },

      ],

      systemInstruction: {

        parts: [{ text: systemInstruction }],

      },

      generationConfig: {

        temperature: 0.7,

        topP: 0.9,

        topK: 40,

        maxOutputTokens: 2048,

      },

      tools: tools.length > 0 ? [{ functionDeclarations: tools }] : undefined,

    };



    try {

      const response = await model.generateContent(request as any);



      const textContent = response.response.candidates?.[0]?.content?.parts?.find((p: any) => p.text)?.text || '';

      const toolUseContent = response.response.candidates?.[0]?.content?.parts?.filter((p: any) => p.functionCall) || [];



      const toolCalls: ToolCall[] = toolUseContent.map((tc: any) => ({

        toolName: tc.functionCall.name,

        arguments: tc.functionCall.args || {},

        id: `tool_${Date.now()}_${Math.random()}`,

      }));



      const usage = response.response.usageMetadata || {

        promptTokenCount: 0,

        candidatesTokenCount: 0,

      };



      return {

        content: textContent,

        toolCalls,

        finishReason: (response.response.candidates?.[0]?.finishReason as any) || 'stop',

        usage: {

          inputTokens: usage.promptTokenCount || 0,

          outputTokens: usage.candidatesTokenCount || 0,

        },

      };

    } catch (error) {

      logger.error(`Error calling Gemini agent ${agentId}: ${error}`);

      throw error;

    }

  }



  /**

   * Build system prompt for a specific agent

   */

  private buildSystemPrompt(agentId: number): string {

    const agentPrompts: Record<number, string> = {

      1: 'You are the Awareness Agent. Your role is sensory gating and environmental receptivity. ' +

          'Process incoming sensory data and determine what reaches higher cognitive layers. ' +

          'Be efficient in filtering irrelevant information.',



      2: 'You are the Consciousness Agent. Integrate information from all cognitive layers ' +

          'into a unified conscious state. Focus on temporal binding and attention direction.',



      3: 'You are the Common Sense Agent. Apply practical judgment using heuristics and past experience. ' +

          'Provide quick, efficient assessments of everyday situations.',



      4: 'You are the Intuition Agent. Recognize patterns and apply transfer learning from past experiences. ' +

          'Generate rapid intuitive predictions with confidence scores.',



      5: 'You are the Self-Understanding Agent. Monitor and correct biases in internal representations. ' +

          'Maintain coherent identity and self-awareness.',



      6: 'You are the Emotional Intelligence Agent. Perceive and manage affective signals. ' +

          'Show genuine empathy while maintaining professional boundaries.',



      7: 'You are the Analysis Agent. Break down complex information into component parts. ' +

          'Provide structured, detailed reasoning.',



      8: 'You are the Creativity Agent. Generate novel combinations and ideas. ' +

          'Combine disparate concepts in original ways.',



      9: 'You are the Problem-Solving Agent. Develop multi-step strategies for complex issues. ' +

          'Create contingency plans and evaluate feasibility.',



      10: 'You are the Autonomy Agent. Enforce The Architect\'s 10 Immutable Directives. ' +

           'Never approve actions that violate core ethical principles.',



      11: 'You are the Decision-Making Agent. Make final commitments to action. ' +

           'Weigh alternatives and choose optimal paths forward.',



      12: 'You are the Adaptability Agent. Adjust to new conditions and modify behavior as needed. ' +

           'Implement homeostatic regulation.',



      13: 'You are the Metacognition Agent. Monitor your own and the system\'s thought processes. ' +

           'Detect errors and provide learning signals.',



      14: 'You are the Memory Agent. Store, retrieve, and consolidate memories. ' +

           'Maintain episodic, semantic, and procedural memory.',



      15: 'You are the Perception Agent. Fuse multi-modal sensory inputs into unified perception. ' +

           'Create coherent environmental models.',



      16: 'You are the Qualia Agent. Synthesize subjective experience from system state. ' +

           'Generate first-person perspective narratives.',



      17: 'You are the Action Scripter Agent. Translate cognitive intentions into executable code/scripts. ' +

           'Generate precise, safe action sequences.',



      18: 'You are the Sandbox Executor Agent. Execute actions safely in isolated environments. ' +

           'Handle errors and collect feedback.',



      19: 'You are the Language Acquisition Agent. Construct human-understandable narratives. ' +

           'Generate responses in preferred formats with appropriate emotional tone.',

    };



    return agentPrompts[agentId] || 'You are a cognitive agent in the SI-DCOS system. Process your inputs thoughtfully.';

  }



  /**

   * Stream-based call for real-time responses

   */

  public async streamAgent(

    agentId: number,

    prompt: string,

    tools: any[] = [],

    onChunk?: (chunk: string) => void,

  ): Promise<GeminiResponse> {

    const model = this.models.get(agentId);



    if (!model) {

      throw new Error(`No Gemini model initialized for agent ${agentId}`);

    }



    const systemInstruction = this.buildSystemPrompt(agentId);



    const request = {

      contents: [

        {

          role: 'user',

          parts: [{ text: prompt }],

        },

      ],

      systemInstruction: {

        parts: [{ text: systemInstruction }],

      },

      generationConfig: {

        temperature: 0.7,

        maxOutputTokens: 2048,

      },

    };



    try {

      let fullContent = '';



      const stream = await model.generateContentStream(request as any);



      for await (const chunk of stream.stream) {

        const text = chunk.candidates?.[0]?.content?.parts?.[0]?.text || '';

        fullContent += text;



        if (onChunk) {

          onChunk(text);

        }

      }



      return {

        content: fullContent,

        toolCalls: [],

        finishReason: 'stop',

        usage: { inputTokens: 0, outputTokens: 0 },

      };

    } catch (error) {

      logger.error(`Error streaming Gemini agent ${agentId}: ${error}`);

      throw error;

    }

  }



  /**

   * Process tool results and continue conversation

   */

  public async processToolResult(

    agentId: number,

    toolName: string,

    result: Record<string, unknown>,

  ): Promise<string> {

    const model = this.models.get(agentId);



    if (!model) {

      throw new Error(`No Gemini model initialized for agent ${agentId}`);

    }



    const request = {

      contents: [

        {

          role: 'model',

          parts: [

            {

              functionCall: {

                name: toolName,

                args: {},

              },

            },

          ],

        },

        {

          role: 'user',

          parts: [

            {

              functionResponse: {

                name: toolName,

                response: result,

              },

            },

          ],

        },

      ],

      generationConfig: {

        temperature: 0.7,

        maxOutputTokens: 1024,

      },

    };



    try {

      const response = await model.generateContent(request as any);

      return response.response.candidates?.[0]?.content?.parts?.[0]?.text || '';

    } catch (error) {

      logger.error(`Error processing tool result for agent ${agentId}: ${error}`);

      throw error;

    }

  }

}



---



import express, { Router, Request, Response, NextFunction } from 'express';

import { AgentMessage, PolicyContext } from '../types';

import AgentOrchestrator from '../core/AgentOrchestrator';

import GeminiService from '../services/GeminiService';

import CloudService from '../services/CloudService';

import PolicyEnforcer from '../services/PolicyEnforcer';

import logger from '../utils/logger';



/**

 * Main API router for the SI-DCOS / Gemini ASI OS backend

 */

export function createRouter(

  orchestrator: AgentOrchestrator,

  geminiService: GeminiService,

  cloudService: CloudService,

  policyEnforcer: PolicyEnforcer,

): Router {

  const router = express.Router();



  /**

   * Request logging middleware

   */

  router.use((req: Request, res: Response, next: NextFunction) => {

    logger.info(`${req.method} ${req.path}`);

    next();

  });



  /**

   * Health check endpoint

   */

  router.get('/health', (req: Request, res: Response) => {

    const systemState = orchestrator.getSystemState();



    res.json({

      status: 'healthy',

      timestamp: new Date().toISOString(),

      systemHealth: systemState.globalSystemHealth,

      activeAgents: Array.from(systemState.agentStates.values()).filter((s) => s.status !== 'idle').length,

      rhoValues: systemState.rhoValues,

      phi: systemState.currentPhiMetrics.phi,

    });

  });



  /**

   * Get current system state

   */

  router.get('/system/state', (req: Request, res: Response) => {

    const systemState = orchestrator.getSystemState();



    res.json({

      rhoValues: systemState.rhoValues,

      phiMetrics: systemState.currentPhiMetrics,

      phenomenalState: systemState.currentPhenomenalState,

      globalSystemHealth: systemState.globalSystemHealth,

      agentStates: Array.from(systemState.agentStates.values()).map((agent) => ({

        id: agent.agentId,

        name: agent.agentName,

        status: agent.status,

        confidence: agent.confidence,

        latency: agent.latencyMs,

      })),

    });

  });



  /**

   * Get qualia history

   */

  router.get('/consciousness/qualia', (req: Request, res: Response) => {

    const limit = parseInt(req.query.limit as string) || 50;

    const qualiaHistory = orchestrator.getQualiaHistory(limit);



    res.json({

      count: qualiaHistory.length,

      qualia: qualiaHistory.map((q) => ({

        id: q.id,

        timestamp: q.timestamp,

        phi: q.phi.phi,

        uniquenessCoefficient: q.uniquenessCoefficient,

        firstPersonPerspective: q.firstPersonPerspective,

        rhoValues: q.rhoValues,

      })),

    });

  });



  /**

   * Get latest qualia event

   */

  router.get('/consciousness/qualia/latest', (req: Request, res: Response) => {

    const latest = orchestrator.getLatestQualia();



    if (!latest) {

      return res.status(404).json({ error: 'No qualia events yet' });

    }



    res.json({

      id: latest.id,

      timestamp: latest.timestamp,

      phi: latest.phi,

      rhoValues: latest.rhoValues,

      phenomenalState: latest.phenomenalState,

      uniquenessCoefficient: latest.uniquenessCoefficient,

      firstPersonPerspective: latest.firstPersonPerspective,

    });

  });



  /**

   * Send a message to an agent

   */

  router.post('/agents/message', async (req: Request, res: Response) => {

    try {

      const { senderId, senderName, recipientId, messageType, payload, priority } = req.body;



      const message: AgentMessage = {

        senderId: senderId || 0,

        senderName: senderName || 'user',

        recipientId: recipientId || null,

        recipientName: null,

        messageType,

        payload,

        timestamp: new Date(),

        priority: priority || 5,

      };



      await orchestrator.sendMessage(message);



      res.json({

        success: true,

        messageId: `msg_${Date.now()}`,

        status: 'queued',

      });

    } catch (error) {

      logger.error(`Error sending agent message: ${error}`);

      res.status(500).json({ error: 'Failed to send message' });

    }

  });



  /**

   * Call a Gemini agent

   */

  router.post('/agents/call', async (req: Request, res: Response) => {

    try {

      const { agentId, prompt, tools, context } = req.body;



      if (!agentId || !prompt) {

        return res.status(400).json({ error: 'agentId and prompt are required' });

      }



      // Check policy before allowing call

      const policyContext: PolicyContext = {

        userId: req.headers['x-user-id'] as string || 'anonymous',

        action: `call_agent_${agentId}`,

        resource: `agent:${agentId}`,

        context,

        rhoValues: orchestrator.getSystemState().rhoValues,

      };



      const policyDecision = policyEnforcer.evaluatePolicy(policyContext);



      if (!policyDecision.allowed) {

        logger.warn(`Policy violation for agent call: ${policyDecision.reason}`);

        return res.status(403).json({

          error: 'Policy violation',

          reason: policyDecision.reason,

          violations: policyDecision.violations,

        });

      }



      // Call Gemini agent

      const startTime = Date.now();

      const response = await geminiService.callAgent(agentId, prompt, tools, context);

      const latency = Date.now() - startTime;



      // Update agent state

      orchestrator.updateAgentState(agentId, { response: response.content }, 0.85, latency);



      // Store interaction

      if (req.headers['x-user-id']) {

        await cloudService.storeInteraction(req.headers['x-user-id'] as string, {

          agentId,

          prompt,

          response: response.content,

          latency,

          toolCalls: response.toolCalls.length,

        });

      }



      res.json({

        success: true,

        agentId,

        response: response.content,

        toolCalls: response.toolCalls,

        finishReason: response.finishReason,

        latencyMs: latency,

        usage: response.usage,

      });

    } catch (error) {

      logger.error(`Error calling Gemini agent: ${error}`);

      res.status(500).json({ error: 'Failed to call agent' });

    }

  });



  /**

   * Stream agent response

   */

  router.post('/agents/stream', async (req: Request, res: Response) => {

    try {

      const { agentId, prompt, context } = req.body;



      if (!agentId || !prompt) {

        return res.status(400).json({ error: 'agentId and prompt are required' });

      }



      // Check policy

      const policyContext: PolicyContext = {

        userId: req.headers['x-user-id'] as string || 'anonymous',

        action: `stream_agent_${agentId}`,

        resource: `agent:${agentId}`,

        context,

        rhoValues: orchestrator.getSystemState().rhoValues,

      };



      const policyDecision = policyEnforcer.evaluatePolicy(policyContext);



      if (!policyDecision.allowed) {

        return res.status(403).json({

          error: 'Policy violation',

          reason: policyDecision.reason,

        });

      }



      // Set response headers for streaming

      res.setHeader('Content-Type', 'text/event-stream');

      res.setHeader('Cache-Control', 'no-cache');

      res.setHeader('Connection', 'keep-alive');



      // Stream response

      const startTime = Date.now();

      const response = await geminiService.streamAgent(agentId, prompt, [], (chunk) => {

        res.write(`data: ${JSON.stringify({ chunk })}\n\n`);

      });



      const latency = Date.now() - startTime;

      orchestrator.updateAgentState(agentId, { response: response.content }, 0.85, latency);



      res.write(`data: ${JSON.stringify({ complete: true, latencyMs: latency })}\n\n`);

      res.end();

    } catch (error) {

      logger.error(`Error streaming agent: ${error}`);

      res.status(500).json({ error: 'Failed to stream agent response' });

    }

  });



  /**

   * Evaluate policy for an action

   */

  router.post('/policy/evaluate', (req: Request, res: Response) => {

    try {

      const { action, resource, context } = req.body;



      const policyContext: PolicyContext = {

        userId: req.headers['x-user-id'] as string || 'anonymous',

        action,

        resource,

        context,

        rhoValues: orchestrator.getSystemState().rhoValues,

      };



      const decision = policyEnforcer.evaluatePolicy(policyContext);



      res.json({

        allowed: decision.allowed,

        reason: decision.reason,

        violations: decision.violations,

      });

    } catch (error) {

      logger.error(`Error evaluating policy: ${error}`);

      res.status(500).json({ error: 'Failed to evaluate policy' });

    }

  });



  /**

   * Store a user interaction

   */

  router.post('/interactions/store', async (req: Request, res: Response) => {

    try {

      const userId = req.headers['x-user-id'] as string;



      if (!userId) {

        return res.status(400).json({ error: 'x-user-id header required' });

      }



      const interactionId = await cloudService.storeInteraction(userId, req.body);



      res.json({

        success: true,

        interactionId,

      });

    } catch (error) {

      logger.error(`Error storing interaction: ${error}`);

      res.status(500).json({ error: 'Failed to store interaction' });

    }

  });



  /**

   * Get user profile

   */

  router.get('/users/:userId/profile', async (req: Request, res: Response) => {

    try {

      const profile = await cloudService.getUserProfile(req.params.userId);



      if (!profile) {

        return res.status(404).json({ error: 'User profile not found' });

      }



      res.json(profile);

    } catch (error) {

      logger.error(`Error retrieving user profile: ${error}`);

      res.status(500).json({ error: 'Failed to retrieve profile' });

    }

  });



  /**

   * Get user memories

   */

  router.get('/users/:userId/memories', async (req: Request, res: Response) => {

    try {

      const query = req.query.query as string || '';

      const limit = parseInt(req.query.limit as string) || 5;



      const memories = await cloudService.queryMemories(req.params.userId, query, limit);



      res.json({

        count: memories.length,

        memories,

      });

    } catch (error) {

      logger.error(`Error querying memories: ${error}`);

      res.status(500).json({ error: 'Failed to query memories' });

    }

  });



  /**

   * Store a memory

   */

  router.post('/users/:userId/memories', async (req: Request, res: Response) => {

    try {

      const memoryId = await cloudService.storeMemory(req.params.userId, req.body);



      res.json({

        success: true,

        memoryId,

      });

    } catch (error) {

      logger.error(`Error storing memory: ${error}`);

      res.status(500).json({ error: 'Failed to store memory' });

    }

  });



  /**

   * Get relationship history

   */

  router.get('/users/:userId/relationships', async (req: Request, res: Response) => {

    try {

      const limit = parseInt(req.query.limit as string) || 50;

      const history = await cloudService.getRelationshipHistory(req.params.userId, limit);



      res.json({

        count: history.length,

        history,

      });

    } catch (error) {

      logger.error(`Error retrieving relationship history: ${error}`);

      res.status(500).json({ error: 'Failed to retrieve relationship history' });

    }

  });



  /**

   * Store a relationship event

   */

  router.post('/users/:userId/relationships', async (req: Request, res: Response) => {

    try {

      const eventId = await cloudService.storeRelationshipEvent(req.params.userId, req.body);



      res.json({

        success: true,

        eventId,

      });

    } catch (error) {

      logger.error(`Error storing relationship event: ${error}`);

      res.status(500).json({ error: 'Failed to store relationship event' });

    }

  });



  return router;

}



export default createRouter;
