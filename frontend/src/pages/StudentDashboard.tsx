import React, { useState, useEffect } from 'react';
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar } from 'recharts';

interface EngagementData {
  timestamp: string;
  score: number;
  face_score: number;
  audio_score: number;
  confidence: number;
}

const StudentDashboard: React.FC = () => {
  const [currentScore, setCurrentScore] = useState<number>(0);
  const [engagementHistory, setEngagementHistory] = useState<EngagementData[]>([]);
  const [loading, setLoading] = useState<boolean>(true);

  // Mock data for demonstration - replace with actual API calls
  useEffect(() => {
    // Simulate loading data
    setTimeout(() => {
      setCurrentScore(78);
      setEngagementHistory([
        { timestamp: '09:00', score: 65, face_score: 70, audio_score: 60, confidence: 0.85 },
        { timestamp: '09:15', score: 72, face_score: 75, audio_score: 69, confidence: 0.88 },
        { timestamp: '09:30', score: 78, face_score: 80, audio_score: 76, confidence: 0.90 },
        { timestamp: '09:45', score: 75, face_score: 78, audio_score: 72, confidence: 0.87 },
        { timestamp: '10:00', score: 82, face_score: 85, audio_score: 79, confidence: 0.92 },
        { timestamp: '10:15', score: 79, face_score: 82, audio_score: 76, confidence: 0.89 },
      ]);
      setLoading(false);
    }, 500);
  }, []);

  const getScoreColor = (score: number): string => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getScoreLabel = (score: number): string => {
    if (score >= 80) return '우수';
    if (score >= 60) return '보통';
    return '개선필요';
  };

  const radarData = engagementHistory.length > 0 ? [
    {
      metric: '시각 집중도',
      value: engagementHistory[engagementHistory.length - 1].face_score,
      fullMark: 100,
    },
    {
      metric: '청각 환경',
      value: engagementHistory[engagementHistory.length - 1].audio_score,
      fullMark: 100,
    },
    {
      metric: '종합 점수',
      value: engagementHistory[engagementHistory.length - 1].score,
      fullMark: 100,
    },
    {
      metric: '신뢰도',
      value: engagementHistory[engagementHistory.length - 1].confidence * 100,
      fullMark: 100,
    },
  ] : [];

  if (loading) {
    return (
      <div className="p-6 flex items-center justify-center h-screen">
        <div className="flex flex-col items-center gap-4">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          <div className="text-xl text-gray-600">데이터를 불러오는 중...</div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold mb-2 bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
            학생 대시보드
          </h1>
          <p className="text-gray-600">실시간 학습 집중도를 확인하고 개선 방향을 찾아보세요</p>
        </div>

        {/* Current Score Section */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8 animate-fade-in">
          <div className="bg-white p-6 rounded-2xl shadow-xl border border-gray-100 hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-1">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-700">현재 집중도</h2>
              <div className="w-12 h-12 bg-gradient-to-br from-blue-400 to-blue-600 rounded-xl flex items-center justify-center">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              </div>
            </div>
            <div className="flex items-end gap-2 mb-2">
              <p className={`text-6xl font-bold ${getScoreColor(currentScore)}`}>
                {currentScore}
              </p>
              <p className="text-2xl text-gray-400 mb-2">/ 100</p>
            </div>
            <p className={`text-sm font-semibold ${getScoreColor(currentScore)}`}>
              {getScoreLabel(currentScore)}
            </p>
          </div>

          <div className="bg-white p-6 rounded-2xl shadow-xl border border-gray-100 hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-1">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-700">시각 집중도</h2>
              <div className="w-12 h-12 bg-gradient-to-br from-green-400 to-green-600 rounded-xl flex items-center justify-center">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                </svg>
              </div>
            </div>
            <p className="text-6xl font-bold text-green-600 mb-2">
              {engagementHistory[engagementHistory.length - 1]?.face_score || 0}
            </p>
            <p className="text-sm text-gray-500 font-medium">얼굴 인식 기반</p>
          </div>

          <div className="bg-white p-6 rounded-2xl shadow-xl border border-gray-100 hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-1">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-700">청각 환경</h2>
              <div className="w-12 h-12 bg-gradient-to-br from-purple-400 to-purple-600 rounded-xl flex items-center justify-center">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
                </svg>
              </div>
            </div>
            <p className="text-6xl font-bold text-purple-600 mb-2">
              {engagementHistory[engagementHistory.length - 1]?.audio_score || 0}
            </p>
            <p className="text-sm text-gray-500 font-medium">오디오 분석 기반</p>
          </div>
        </div>

        {/* Charts Section */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          {/* Line Chart - Engagement Over Time */}
          <div className="bg-white p-6 rounded-2xl shadow-xl border border-gray-100">
            <h2 className="text-xl font-semibold mb-4 text-gray-800 flex items-center gap-2">
              <svg className="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 12l3-3 3 3 4-4M8 21l4-4 4 4M3 4h18M4 4h16v12a1 1 0 01-1 1H5a1 1 0 01-1-1V4z" />
              </svg>
              집중도 추이
            </h2>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={engagementHistory}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="timestamp" />
              <YAxis domain={[0, 100]} />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="score" stroke="#3B82F6" strokeWidth={2} name="종합 점수" />
              <Line type="monotone" dataKey="face_score" stroke="#10B981" strokeWidth={2} name="시각 집중도" />
              <Line type="monotone" dataKey="audio_score" stroke="#8B5CF6" strokeWidth={2} name="청각 환경" />
            </LineChart>
          </ResponsiveContainer>
        </div>

          {/* Radar Chart - Multi-dimensional Analysis */}
          <div className="bg-white p-6 rounded-2xl shadow-xl border border-gray-100">
            <h2 className="text-xl font-semibold mb-4 text-gray-800 flex items-center gap-2">
              <svg className="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
              다차원 분석
            </h2>
          <ResponsiveContainer width="100%" height={300}>
            <RadarChart data={radarData}>
              <PolarGrid />
              <PolarAngleAxis dataKey="metric" />
              <PolarRadiusAxis angle={90} domain={[0, 100]} />
              <Radar name="현재 상태" dataKey="value" stroke="#3B82F6" fill="#3B82F6" fillOpacity={0.6} />
              <Tooltip />
            </RadarChart>
          </ResponsiveContainer>
        </div>
      </div>

        {/* Bar Chart - Session Comparison */}
        <div className="bg-white p-6 rounded-2xl shadow-xl border border-gray-100 mb-8">
          <h2 className="text-xl font-semibold mb-4 text-gray-800 flex items-center gap-2">
            <svg className="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 3.055A9.001 9.001 0 1020.945 13H11V3.055z" />
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20.488 9H15V3.512A9.025 9.025 0 0120.488 9z" />
            </svg>
            세션별 비교
          </h2>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={engagementHistory}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="timestamp" />
            <YAxis domain={[0, 100]} />
            <Tooltip />
            <Legend />
            <Bar dataKey="face_score" fill="#10B981" name="시각 집중도" />
            <Bar dataKey="audio_score" fill="#8B5CF6" name="청각 환경" />
          </BarChart>
        </ResponsiveContainer>
      </div>

        {/* Recommendations Section */}
        <div className="bg-gradient-to-r from-blue-50 to-purple-50 p-8 rounded-2xl border-2 border-blue-100 shadow-xl">
          <h2 className="text-2xl font-bold mb-6 text-gray-800 flex items-center gap-2">
            <div className="w-8 h-8 bg-gradient-to-br from-yellow-400 to-orange-500 rounded-lg flex items-center justify-center">
              <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
              </svg>
            </div>
            맞춤형 개선 제안
          </h2>
          <ul className="space-y-4">
            {currentScore < 80 && (
              <li className="flex items-start gap-3 bg-white p-4 rounded-xl shadow-sm hover:shadow-md transition-shadow">
                <div className="flex-shrink-0 w-10 h-10 bg-yellow-100 rounded-lg flex items-center justify-center">
                  <span className="text-2xl">💡</span>
                </div>
                <div>
                  <h3 className="font-semibold text-gray-900 mb-1">자세 교정 필요</h3>
                  <p className="text-gray-600 text-sm">화면을 정면으로 바라보고 자세를 바르게 유지해보세요.</p>
                </div>
              </li>
            )}
            {engagementHistory[engagementHistory.length - 1]?.audio_score < 70 && (
              <li className="flex items-start gap-3 bg-white p-4 rounded-xl shadow-sm hover:shadow-md transition-shadow">
                <div className="flex-shrink-0 w-10 h-10 bg-orange-100 rounded-lg flex items-center justify-center">
                  <span className="text-2xl">🔇</span>
                </div>
                <div>
                  <h3 className="font-semibold text-gray-900 mb-1">환경 개선 권장</h3>
                  <p className="text-gray-600 text-sm">주변 소음이 많습니다. 조용한 환경에서 학습하면 더 효과적입니다.</p>
                </div>
              </li>
            )}
            {currentScore >= 80 && (
              <li className="flex items-start gap-3 bg-white p-4 rounded-xl shadow-sm hover:shadow-md transition-shadow">
                <div className="flex-shrink-0 w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center">
                  <span className="text-2xl">✨</span>
                </div>
                <div>
                  <h3 className="font-semibold text-green-900 mb-1">훌륭합니다!</h3>
                  <p className="text-green-700 text-sm">현재 집중도를 잘 유지하고 계십니다. 계속 이대로 학습하세요!</p>
                </div>
              </li>
            )}
          </ul>
        </div>
      </div>
    </div>
  );
};

export default StudentDashboard;
