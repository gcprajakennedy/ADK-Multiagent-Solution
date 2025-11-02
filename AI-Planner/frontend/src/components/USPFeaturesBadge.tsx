import { Cloud, Heart, Shield, Phone, AlertTriangle, Shirt, MapPin, Calendar, DollarSign, Sparkles, Activity, Globe } from 'lucide-react';

const USPFeaturesBadge = () => {
  const features = [
    { icon: Cloud, label: 'Live Weather', color: 'from-blue-500 to-cyan-500' },
    { icon: Activity, label: 'Hospitals', color: 'from-red-500 to-pink-500' },
    { icon: Heart, label: 'Cultural Tips', color: 'from-amber-500 to-orange-500' },
    { icon: Shield, label: 'Safety Info', color: 'from-green-500 to-emerald-500' },
    { icon: Phone, label: 'Emergency', color: 'from-purple-500 to-indigo-500' },
    { icon: Shirt, label: 'Packing Guide', color: 'from-pink-500 to-rose-500' },
    { icon: MapPin, label: 'Hidden Gems', color: 'from-teal-500 to-cyan-500' },
    { icon: Calendar, label: 'Day Plans', color: 'from-indigo-500 to-blue-500' },
    { icon: DollarSign, label: 'Budget Track', color: 'from-green-500 to-lime-500' },
    { icon: Sparkles, label: 'AI Powered', color: 'from-yellow-500 to-amber-500' },
    { icon: Globe, label: 'Local Insights', color: 'from-blue-500 to-indigo-500' },
    { icon: AlertTriangle, label: 'Travel Alerts', color: 'from-orange-500 to-red-500' },
  ];

  return (
    <div className="bg-gradient-to-br from-indigo-50 via-purple-50 to-pink-50 rounded-2xl shadow-xl p-6 mb-6 border-2 border-indigo-200">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h2 className="text-2xl font-bold text-gray-900 flex items-center">
            <Sparkles className="h-6 w-6 mr-2 text-indigo-600" />
            12+ Premium Features Included
          </h2>
          <p className="text-sm text-gray-600 mt-1">
            Everything you need for a perfect trip, all in one place
          </p>
        </div>
        <div className="hidden md:block bg-gradient-to-r from-green-500 to-emerald-500 text-white px-4 py-2 rounded-full text-sm font-semibold shadow-lg">
          ✨ AI Enhanced
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
        {features.map((feature, index) => {
          const Icon = feature.icon;
          return (
            <div
              key={index}
              className="bg-white rounded-lg p-3 shadow-md hover:shadow-lg transition-all duration-300 hover:scale-105 border border-gray-200 group"
            >
              <div className={`bg-gradient-to-br ${feature.color} w-10 h-10 rounded-full flex items-center justify-center mb-2 group-hover:scale-110 transition-transform`}>
                <Icon className="h-5 w-5 text-white" />
              </div>
              <p className="text-xs font-semibold text-gray-800 leading-tight">
                {feature.label}
              </p>
            </div>
          );
        })}
      </div>

      <div className="mt-4 flex items-center justify-center space-x-2 text-xs text-gray-500">
        <div className="flex items-center">
          <span className="w-2 h-2 bg-green-500 rounded-full mr-1 animate-pulse"></span>
          <span>Real-time data</span>
        </div>
        <span>•</span>
        <div className="flex items-center">
          <span className="w-2 h-2 bg-purple-500 rounded-full mr-1 animate-pulse"></span>
          <span>AI-generated insights</span>
        </div>
        <span>•</span>
        <div className="flex items-center">
          <span className="w-2 h-2 bg-blue-500 rounded-full mr-1 animate-pulse"></span>
          <span>Updated hourly</span>
        </div>
      </div>
    </div>
  );
};

export default USPFeaturesBadge;
