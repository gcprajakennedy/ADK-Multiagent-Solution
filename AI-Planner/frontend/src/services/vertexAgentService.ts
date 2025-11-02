/**
 * Service for interacting with Vertex AI deployed agent
 */
import axios from 'axios';

// Get API URL from environment or use default
const API_URL = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000';

export interface VertexChatRequest {
  message: string;
  session_id?: string;
  user_id?: string;
}

export interface VertexChatResponse {
  success: boolean;
  response: string;
  session_id: string;
  agent: string;
  mode: string;
}

export interface VertexStatus {
  available: boolean;
  resource_id?: string;
  mode?: string;
  type?: string;
  message?: string;
}

export const vertexAgentService = {
  /**
   * Check if Vertex AI agent is available
   */
  async checkStatus(): Promise<VertexStatus> {
    try {
      const response = await axios.get<VertexStatus>(`${API_URL}/api/v1/vertex/status`);
      return response.data;
    } catch (error) {
      console.error('Error checking Vertex AI status:', error);
      return { available: false, message: 'Failed to check status' };
    }
  },

  /**
   * Chat with Vertex AI agent (blocking)
   */
  async chat(request: VertexChatRequest): Promise<VertexChatResponse> {
    const response = await axios.post<VertexChatResponse>(
      `${API_URL}/api/v1/vertex/chat`,
      request
    );
    return response.data;
  },

  /**
   * Chat with Vertex AI agent (streaming with Server-Sent Events)
   */
  streamChat(
    request: VertexChatRequest,
    onMessage: (data: any) => void,
    onError: (error: Error) => void,
    onComplete?: () => void
  ): EventSource {
    const params = new URLSearchParams({
      message: request.message,
      user_id: request.user_id || 'default',
      ...(request.session_id && { session_id: request.session_id })
    });

    const eventSource = new EventSource(
      `${API_URL}/api/v1/vertex/chat/stream?${params}`
    );

    eventSource.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        
        if (data.done) {
          eventSource.close();
          if (onComplete) onComplete();
        } else if (data.error) {
          onError(new Error(data.error));
          eventSource.close();
        } else {
          onMessage(data);
        }
      } catch (error) {
        onError(error as Error);
        eventSource.close();
      }
    };

    eventSource.onerror = (error) => {
      console.error('EventSource error:', error);
      onError(new Error('Connection to agent failed'));
      eventSource.close();
    };

    return eventSource;
  },

  /**
   * Generate trip itinerary using Vertex AI agent
   */
  generateItinerary(params: {
    destination: string;
    startDate: string;
    endDate: string;
    budget?: number;
    travelers?: number;
    interests?: string[];
    user_id?: string;
  }, 
  onMessage: (data: any) => void,
  onError: (error: Error) => void,
  onComplete?: () => void
  ): EventSource {
    const message = `Plan a trip to ${params.destination} from ${params.startDate} to ${params.endDate}. ${
      params.budget ? `Budget: ₹${params.budget}. ` : ''
    }${
      params.travelers ? `Number of travelers: ${params.travelers}. ` : ''
    }${
      params.interests && params.interests.length > 0
        ? `Interests: ${params.interests.join(', ')}.`
        : ''
    } Please create a detailed day-by-day itinerary with activities, accommodation suggestions, and estimated costs.`;

    return this.streamChat({
      message,
      user_id: params.user_id || 'default'
    }, onMessage, onError, onComplete);
  }
};
