import { useState } from 'react';
import { Server, CheckCircle, ExternalLink } from 'lucide-react';

const MCPServerStatus = () => {
  const [isExpanded, setIsExpanded] = useState(false);

  return (
    <div className="fixed bottom-4 right-4 z-50">
      {/* Floating Button */}
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="bg-gradient-to-r from-purple-600 to-indigo-600 text-white px-4 py-3 rounded-full shadow-lg hover:shadow-xl transition-all flex items-center space-x-2 animate-pulse-slow"
      >
        <Server className="h-5 w-5" />
        <span className="font-semibold">MCP Server</span>
        {isExpanded ? (
          <span className="text-xs">▼</span>
        ) : (
          <span className="text-xs">▲</span>
        )}
      </button>

      {/* Expanded Panel */}
      {isExpanded && (
        <div className="absolute bottom-16 right-0 bg-white rounded-lg shadow-2xl p-6 w-96 border-2 border-purple-200 animate-slide-up">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-bold text-gray-900 flex items-center">
              <Server className="h-5 w-5 mr-2 text-purple-600" />
              MCP Protocol Server
            </h3>
            <div className="flex items-center space-x-1">
              <CheckCircle className="h-4 w-4 text-green-500" />
              <span className="text-xs text-green-600 font-semibold">Active</span>
            </div>
          </div>

          <div className="bg-gradient-to-br from-purple-50 to-indigo-50 rounded-lg p-4 mb-4 border border-purple-200">
            <p className="text-sm text-gray-700 mb-2">
              <strong className="text-purple-900">Cultural Insights Service</strong>
            </p>
            <p className="text-xs text-gray-600">
              This service runs independently via the Model Context Protocol (MCP) and can be <strong>reused by ANY travel application</strong> without code changes.
            </p>
          </div>

          <div className="space-y-3">
            <div className="flex items-start space-x-2">
              <CheckCircle className="h-4 w-4 text-green-500 mt-0.5 flex-shrink-0" />
              <div>
                <p className="text-sm font-semibold text-gray-900">Modular Architecture</p>
                <p className="text-xs text-gray-600">Independent service lifecycle</p>
              </div>
            </div>

            <div className="flex items-start space-x-2">
              <CheckCircle className="h-4 w-4 text-green-500 mt-0.5 flex-shrink-0" />
              <div>
                <p className="text-sm font-semibold text-gray-900">Standardized Protocol</p>
                <p className="text-xs text-gray-600">JSON-RPC over WebSocket/HTTP</p>
              </div>
            </div>

            <div className="flex items-start space-x-2">
              <CheckCircle className="h-4 w-4 text-green-500 mt-0.5 flex-shrink-0" />
              <div>
                <p className="text-sm font-semibold text-gray-900">Cross-Platform Reusability</p>
                <p className="text-xs text-gray-600">Works with any client application</p>
              </div>
            </div>
          </div>

          <div className="mt-4 pt-4 border-t border-gray-200">
            <a
              href="https://modelcontextprotocol.io"
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center justify-center space-x-2 text-sm text-purple-600 hover:text-purple-700 font-semibold"
            >
              <ExternalLink className="h-4 w-4" />
              <span>Learn more about MCP</span>
            </a>
          </div>
        </div>
      )}

      <style>{`
        @keyframes pulse-slow {
          0%, 100% {
            opacity: 1;
          }
          50% {
            opacity: 0.8;
          }
        }

        @keyframes slide-up {
          from {
            opacity: 0;
            transform: translateY(10px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }

        .animate-pulse-slow {
          animation: pulse-slow 3s ease-in-out infinite;
        }

        .animate-slide-up {
          animation: slide-up 0.3s ease-out;
        }
      `}</style>
    </div>
  );
};

export default MCPServerStatus;
