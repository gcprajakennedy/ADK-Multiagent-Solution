/**
 * React hook for using Vertex AI agent
 */
import { useState, useEffect, useCallback } from 'react';
import { vertexAgentService, VertexChatResponse, VertexStatus } from '../services/vertexAgentService';

export const useVertexAgent = () => {
  const [status, setStatus] = useState<VertexStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [sessionId, setSessionId] = useState<string | undefined>();
  const [streamedContent, setStreamedContent] = useState<string>('');

  // Check agent status on mount
  useEffect(() => {
    const checkStatus = async () => {
      const agentStatus = await vertexAgentService.checkStatus();
      setStatus(agentStatus);
    };
    checkStatus();
  }, []);

  /**
   * Send a message to the agent
   */
  const chat = useCallback(async (message: string, userId?: string): Promise<VertexChatResponse | null> => {
    setLoading(true);
    setError(null);

    try {
      const response = await vertexAgentService.chat({
        message,
        session_id: sessionId,
        user_id: userId
      });

      // Save session ID for context continuity
      setSessionId(response.session_id);
      
      return response;
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to communicate with agent';
      setError(errorMessage);
      return null;
    } finally {
      setLoading(false);
    }
  }, [sessionId]);

  /**
   * Generate itinerary using the agent
   */
  const generateItinerary = useCallback((params: {
    destination: string;
    startDate: string;
    endDate: string;
    budget?: number;
    travelers?: number;
    interests?: string[];
    userId?: string;
  }) => {
    setLoading(true);
    setError(null);
    setStreamedContent('');

    const onMessage = (data: any) => {
      if (data.chunk) {
        setStreamedContent(prev => prev + data.chunk);
      }
      if (data.session_id) {
        setSessionId(data.session_id);
      }
    };

    const onError = (err: Error) => {
      setError(err.message || 'An unknown streaming error occurred');
      setLoading(false);
    };

    const onComplete = () => {
      setLoading(false);
    };

    vertexAgentService.generateItinerary(
      { ...params, user_id: params.userId },
      onMessage,
      onError,
      onComplete
    );
  }, []);

  /**
   * Reset session
   */
  const resetSession = useCallback(() => {
    setSessionId(undefined);
    setError(null);
  }, []);

  return {
    status,
    loading,
    error,
    streamedContent,
    sessionId,
    chat,
    generateItinerary,
    resetSession,
    isAvailable: status?.available || false
  };
};
