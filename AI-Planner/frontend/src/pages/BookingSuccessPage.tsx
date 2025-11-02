import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { CheckCircle, Download, Calendar, Share2, MapPin, Mail } from 'lucide-react';

const BookingSuccessPage = () => {
  const { bookingId } = useParams();
  const [showConfetti, setShowConfetti] = useState(true);

  useEffect(() => {
    // Hide confetti after 5 seconds
    const timer = setTimeout(() => {
      setShowConfetti(false);
    }, 5000);

    return () => clearTimeout(timer);
  }, []);

  const handleDownload = () => {
    // TODO: Generate and download PDF itinerary
    console.log('Downloading itinerary...');
  };

  const handleShare = () => {
    // TODO: Open share dialog
    console.log('Sharing trip...');
  };

  const handleAddToCalendar = () => {
    // TODO: Generate calendar event
    console.log('Adding to calendar...');
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 py-12">
      {/* Confetti Animation */}
      {showConfetti && (
        <div className="fixed inset-0 pointer-events-none z-50">
          <div className="confetti-container">
            {[...Array(50)].map((_, i) => (
              <div
                key={i}
                className="confetti"
                style={{
                  left: `${Math.random() * 100}%`,
                  animationDelay: `${Math.random() * 3}s`,
                  backgroundColor: ['#ff6b6b', '#4ecdc4', '#45b7d1', '#f9ca24', '#6c5ce7'][Math.floor(Math.random() * 5)]
                }}
              />
            ))}
          </div>
        </div>
      )}

      <div className="container mx-auto px-4 max-w-4xl">
        {/* Success Header */}
        <div className="text-center mb-12 animate-fade-in">
          <div className="inline-flex items-center justify-center w-24 h-24 bg-green-100 rounded-full mb-6 animate-scale-in">
            <CheckCircle className="h-16 w-16 text-green-600 animate-bounce-slow" />
          </div>
          
          <h1 className="text-4xl md:text-5xl font-bold text-gray-900 mb-4">
            🎉 Booking Confirmed!
          </h1>
          
          <p className="text-xl text-gray-600 mb-2">
            Your dream trip is all set!
          </p>
          
          <p className="text-lg text-gray-500">
            Booking ID: <span className="font-mono font-semibold text-blue-600">{bookingId || 'BK' + Date.now()}</span>
          </p>
        </div>

        {/* Confirmation Card */}
        <div className="bg-white rounded-2xl shadow-xl p-8 mb-8 animate-slide-up">
          <div className="border-l-4 border-green-500 pl-6 mb-6">
            <h2 className="text-2xl font-bold text-gray-900 mb-2">
              What's Next?
            </h2>
            <p className="text-gray-600">
              We've sent a confirmation email with your complete itinerary and booking details.
            </p>
          </div>

          {/* Next Steps Checklist */}
          <div className="space-y-4 mb-8">
            <div className="flex items-start space-x-3">
              <div className="flex-shrink-0 w-8 h-8 bg-green-100 rounded-full flex items-center justify-center">
                <Mail className="h-5 w-5 text-green-600" />
              </div>
              <div>
                <h3 className="font-semibold text-gray-900">Check your email</h3>
                <p className="text-sm text-gray-600">Confirmation sent to your registered email</p>
              </div>
            </div>

            <div className="flex items-start space-x-3">
              <div className="flex-shrink-0 w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                <Download className="h-5 w-5 text-blue-600" />
              </div>
              <div>
                <h3 className="font-semibold text-gray-900">Download your itinerary</h3>
                <p className="text-sm text-gray-600">Keep it handy during your trip</p>
              </div>
            </div>

            <div className="flex items-start space-x-3">
              <div className="flex-shrink-0 w-8 h-8 bg-purple-100 rounded-full flex items-center justify-center">
                <Calendar className="h-5 w-5 text-purple-600" />
              </div>
              <div>
                <h3 className="font-semibold text-gray-900">Add to calendar</h3>
                <p className="text-sm text-gray-600">Never miss your travel dates</p>
              </div>
            </div>

            <div className="flex items-start space-x-3">
              <div className="flex-shrink-0 w-8 h-8 bg-pink-100 rounded-full flex items-center justify-center">
                <MapPin className="h-5 w-5 text-pink-600" />
              </div>
              <div>
                <h3 className="font-semibold text-gray-900">Review your itinerary</h3>
                <p className="text-sm text-gray-600">Make any last-minute changes</p>
              </div>
            </div>
          </div>

          {/* Action Buttons */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <button
              onClick={handleDownload}
              className="flex items-center justify-center space-x-2 bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 transition-colors shadow-lg hover:shadow-xl"
            >
              <Download className="h-5 w-5" />
              <span>Download PDF</span>
            </button>

            <button
              onClick={handleAddToCalendar}
              className="flex items-center justify-center space-x-2 bg-purple-600 text-white px-6 py-3 rounded-lg hover:bg-purple-700 transition-colors shadow-lg hover:shadow-xl"
            >
              <Calendar className="h-5 w-5" />
              <span>Add to Calendar</span>
            </button>

            <button
              onClick={handleShare}
              className="flex items-center justify-center space-x-2 bg-pink-600 text-white px-6 py-3 rounded-lg hover:bg-pink-700 transition-colors shadow-lg hover:shadow-xl"
            >
              <Share2 className="h-5 w-5" />
              <span>Share Trip</span>
            </button>
          </div>
        </div>

        {/* Travel Tips Card */}
        <div className="bg-gradient-to-r from-amber-50 to-orange-50 rounded-2xl p-6 mb-8 border border-amber-200">
          <h3 className="text-lg font-bold text-gray-900 mb-3">
            ✨ Pre-Travel Tips
          </h3>
          <ul className="space-y-2 text-sm text-gray-700">
            <li className="flex items-start">
              <span className="mr-2">📋</span>
              <span>Verify all booking confirmations 48 hours before departure</span>
            </li>
            <li className="flex items-start">
              <span className="mr-2">🎒</span>
              <span>Pack according to weather forecast and activities</span>
            </li>
            <li className="flex items-start">
              <span className="mr-2">💳</span>
              <span>Keep digital and physical copies of important documents</span>
            </li>
            <li className="flex items-start">
              <span className="mr-2">📱</span>
              <span>Download offline maps and save emergency contacts</span>
            </li>
          </ul>
        </div>

        {/* Navigation Buttons */}
        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <Link
            to="/my-trips"
            className="flex items-center justify-center space-x-2 bg-white text-blue-600 px-8 py-3 rounded-lg border-2 border-blue-600 hover:bg-blue-50 transition-colors font-semibold"
          >
            <span>View All My Trips</span>
          </Link>

          <Link
            to="/"
            className="flex items-center justify-center space-x-2 bg-gradient-to-r from-blue-600 to-indigo-600 text-white px-8 py-3 rounded-lg hover:from-blue-700 hover:to-indigo-700 transition-colors font-semibold shadow-lg"
          >
            <span>Plan Another Trip</span>
          </Link>
        </div>
      </div>

      <style>{`
        @keyframes fade-in {
          from {
            opacity: 0;
          }
          to {
            opacity: 1;
          }
        }

        @keyframes scale-in {
          from {
            transform: scale(0);
          }
          to {
            transform: scale(1);
          }
        }

        @keyframes slide-up {
          from {
            opacity: 0;
            transform: translateY(20px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }

        @keyframes bounce-slow {
          0%, 100% {
            transform: translateY(0);
          }
          50% {
            transform: translateY(-10px);
          }
        }

        @keyframes confetti-fall {
          to {
            transform: translateY(100vh) rotate(360deg);
          }
        }

        .animate-fade-in {
          animation: fade-in 0.8s ease-out;
        }

        .animate-scale-in {
          animation: scale-in 0.5s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        }

        .animate-slide-up {
          animation: slide-up 0.6s ease-out;
        }

        .animate-bounce-slow {
          animation: bounce-slow 2s ease-in-out infinite;
        }

        .confetti {
          position: absolute;
          width: 10px;
          height: 10px;
          top: -10px;
          animation: confetti-fall 3s linear forwards;
        }

        .confetti-container {
          width: 100%;
          height: 100%;
          overflow: hidden;
        }
      `}</style>
    </div>
  );
};

export default BookingSuccessPage;
