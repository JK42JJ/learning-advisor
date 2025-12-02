import React, { useState, useEffect } from 'react';
import { BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

interface StudentData {
  id: string;
  name: string;
  score: number;
  face_score: number;
  audio_score: number;
  status: 'excellent' | 'good' | 'needs-attention';
  last_update: string;
}

const TeacherDashboard: React.FC = () => {
  const [classAverage, setClassAverage] = useState<number>(0);
  const [students, setStudents] = useState<StudentData[]>([]);
  const [selectedStudent, setSelectedStudent] = useState<StudentData | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  // Mock data for demonstration - replace with actual API calls
  useEffect(() => {
    setTimeout(() => {
      const mockStudents: StudentData[] = [
        { id: '1', name: '김민준', score: 85, face_score: 88, audio_score: 82, status: 'excellent', last_update: '10:15' },
        { id: '2', name: '이서연', score: 78, face_score: 80, audio_score: 76, status: 'good', last_update: '10:14' },
        { id: '3', name: '박지호', score: 92, face_score: 95, audio_score: 89, status: 'excellent', last_update: '10:15' },
        { id: '4', name: '최수진', score: 65, face_score: 68, audio_score: 62, status: 'good', last_update: '10:13' },
        { id: '5', name: '정우성', score: 45, face_score: 50, audio_score: 40, status: 'needs-attention', last_update: '10:12' },
        { id: '6', name: '강예린', score: 88, face_score: 90, audio_score: 86, status: 'excellent', last_update: '10:15' },
        { id: '7', name: '윤태양', score: 72, face_score: 75, audio_score: 69, status: 'good', last_update: '10:14' },
        { id: '8', name: '임하늘', score: 55, face_score: 58, audio_score: 52, status: 'needs-attention', last_update: '10:11' },
      ];
      setStudents(mockStudents);
      setClassAverage(Math.round(mockStudents.reduce((acc, s) => acc + s.score, 0) / mockStudents.length));
      setLoading(false);
    }, 500);
  }, []);

  const getStatusColor = (status: string): string => {
    switch (status) {
      case 'excellent': return 'bg-green-100 text-green-800';
      case 'good': return 'bg-yellow-100 text-yellow-800';
      case 'needs-attention': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getStatusLabel = (status: string): string => {
    switch (status) {
      case 'excellent': return '우수';
      case 'good': return '양호';
      case 'needs-attention': return '주의필요';
      default: return '알 수 없음';
    }
  };

  const statusDistribution = [
    { name: '우수', value: students.filter(s => s.status === 'excellent').length, color: '#10B981' },
    { name: '양호', value: students.filter(s => s.status === 'good').length, color: '#F59E0B' },
    { name: '주의필요', value: students.filter(s => s.status === 'needs-attention').length, color: '#EF4444' },
  ];

  const needsAttention = students.filter(s => s.status === 'needs-attention');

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
    <div className="min-h-screen bg-gradient-to-br from-green-50 via-white to-blue-50 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold mb-2 bg-gradient-to-r from-green-600 to-blue-600 bg-clip-text text-transparent">
            교사 대시보드
          </h1>
          <p className="text-gray-600">학급 전체의 학습 집중도를 모니터링하고 관리하세요</p>
        </div>

        {/* Class Overview */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8 animate-fade-in">
          <div className="bg-white p-6 rounded-2xl shadow-xl border border-gray-100 hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-1">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-700">학급 평균</h2>
              <div className="w-12 h-12 bg-gradient-to-br from-blue-400 to-blue-600 rounded-xl flex items-center justify-center">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                </svg>
              </div>
            </div>
            <div className="flex items-end gap-2 mb-2">
              <p className="text-6xl font-bold text-blue-600">{classAverage}</p>
              <p className="text-2xl text-gray-400 mb-2">점</p>
            </div>
            <p className="text-sm text-gray-500 font-medium">전체 학생 평균</p>
          </div>

          <div className="bg-white p-6 rounded-2xl shadow-xl border border-gray-100 hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-1">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-700">우수 학생</h2>
              <div className="w-12 h-12 bg-gradient-to-br from-green-400 to-green-600 rounded-xl flex items-center justify-center">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z" />
                </svg>
              </div>
            </div>
            <div className="flex items-end gap-2 mb-2">
              <p className="text-6xl font-bold text-green-600">
                {students.filter(s => s.status === 'excellent').length}
              </p>
              <p className="text-2xl text-gray-400 mb-2">명</p>
            </div>
            <p className="text-sm text-gray-500 font-medium">80점 이상</p>
          </div>

          <div className="bg-white p-6 rounded-2xl shadow-xl border border-gray-100 hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-1">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-700">양호 학생</h2>
              <div className="w-12 h-12 bg-gradient-to-br from-yellow-400 to-yellow-600 rounded-xl flex items-center justify-center">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14.828 14.828a4 4 0 01-5.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
            </div>
            <div className="flex items-end gap-2 mb-2">
              <p className="text-6xl font-bold text-yellow-600">
                {students.filter(s => s.status === 'good').length}
              </p>
              <p className="text-2xl text-gray-400 mb-2">명</p>
            </div>
            <p className="text-sm text-gray-500 font-medium">60-79점</p>
          </div>

          <div className="bg-white p-6 rounded-2xl shadow-xl border border-gray-100 hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-1">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-700">주의 필요</h2>
              <div className="w-12 h-12 bg-gradient-to-br from-red-400 to-red-600 rounded-xl flex items-center justify-center">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                </svg>
              </div>
            </div>
            <div className="flex items-end gap-2 mb-2">
              <p className="text-6xl font-bold text-red-600">
                {needsAttention.length}
              </p>
              <p className="text-2xl text-gray-400 mb-2">명</p>
            </div>
            <p className="text-sm text-gray-500 font-medium">60점 미만</p>
          </div>
        </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        {/* Bar Chart - Student Rankings */}
        <div className="bg-white p-6 rounded-2xl shadow-xl border border-gray-100">
          <h2 className="text-xl font-semibold mb-4 text-gray-800 flex items-center gap-2">
            <svg className="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
            학생별 집중도 순위
          </h2>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={students.sort((a, b) => b.score - a.score)}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis domain={[0, 100]} />
              <Tooltip />
              <Legend />
              <Bar dataKey="score" fill="#3B82F6" name="집중도 점수" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Pie Chart - Status Distribution */}
        <div className="bg-white p-6 rounded-2xl shadow-xl border border-gray-100">
          <h2 className="text-xl font-semibold mb-4 text-gray-800 flex items-center gap-2">
            <svg className="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 3.055A9.001 9.001 0 1020.945 13H11V3.055z" />
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20.488 9H15V3.512A9.025 9.025 0 0120.488 9z" />
            </svg>
            학급 집중도 분포
          </h2>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={statusDistribution}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, value }) => `${name}: ${value}명`}
                outerRadius={100}
                fill="#8884d8"
                dataKey="value"
              >
                {statusDistribution.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Student List */}
      <div className="bg-white p-6 rounded-2xl shadow-xl border border-gray-100 mb-8">
        <h2 className="text-xl font-semibold mb-4 text-gray-800 flex items-center gap-2">
          <svg className="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
          </svg>
          학생 목록
        </h2>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">이름</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">종합 점수</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">시각 집중도</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">청각 환경</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">상태</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">마지막 업데이트</th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {students.map((student) => (
                <tr
                  key={student.id}
                  className="hover:bg-gray-50 cursor-pointer"
                  onClick={() => setSelectedStudent(student)}
                >
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">{student.name}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{student.score}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{student.face_score}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{student.audio_score}</td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full ${getStatusColor(student.status)}`}>
                      {getStatusLabel(student.status)}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{student.last_update}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Alerts Section */}
      {needsAttention.length > 0 && (
        <div className="bg-gradient-to-r from-red-50 to-orange-50 border-2 border-red-200 p-8 rounded-2xl shadow-xl">
          <div className="flex items-start">
            <div className="flex-shrink-0">
              <div className="w-10 h-10 bg-gradient-to-br from-red-400 to-red-600 rounded-xl flex items-center justify-center">
                <svg className="h-6 w-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                </svg>
              </div>
            </div>
            <div className="ml-4 flex-1">
              <h3 className="text-xl font-bold text-red-900 mb-4 flex items-center gap-2">
                주의가 필요한 학생
              </h3>
              <ul className="space-y-3">
                {needsAttention.map((student) => (
                  <li key={student.id} className="flex items-start gap-3 bg-white p-4 rounded-xl shadow-sm hover:shadow-md transition-shadow">
                    <div className="flex-shrink-0 w-8 h-8 bg-red-100 rounded-lg flex items-center justify-center">
                      <span className="text-lg font-bold text-red-600">!</span>
                    </div>
                    <div className="flex-1">
                      <p className="font-semibold text-gray-900 mb-1">{student.name}</p>
                      <p className="text-sm text-gray-600">
                        집중도: <span className="font-semibold text-red-600">{student.score}점</span> (시각: {student.face_score}, 청각: {student.audio_score})
                      </p>
                    </div>
                  </li>
                ))}
              </ul>
              <div className="mt-4 flex items-start gap-2 bg-white p-4 rounded-xl">
                <div className="flex-shrink-0 w-6 h-6 bg-yellow-100 rounded-full flex items-center justify-center">
                  <span className="text-sm">💡</span>
                </div>
                <p className="text-sm text-gray-700">
                  이 학생들에게 개별 지도나 환경 개선이 필요할 수 있습니다.
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Selected Student Modal */}
      {selectedStudent && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4" onClick={() => setSelectedStudent(null)}>
          <div className="bg-white p-8 rounded-2xl shadow-2xl max-w-md w-full transform transition-all" onClick={(e) => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-2xl font-bold text-gray-900">{selectedStudent.name}</h3>
              <span className={`px-3 py-1 text-xs font-semibold rounded-full ${getStatusColor(selectedStudent.status)}`}>
                {getStatusLabel(selectedStudent.status)}
              </span>
            </div>
            <div className="space-y-6">
              <div className="bg-gradient-to-br from-blue-50 to-blue-100 p-4 rounded-xl">
                <p className="text-sm text-blue-600 font-medium mb-1">종합 점수</p>
                <div className="flex items-end gap-2">
                  <p className="text-5xl font-bold text-blue-600">{selectedStudent.score}</p>
                  <p className="text-xl text-blue-400 mb-1">/ 100</p>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="bg-gradient-to-br from-green-50 to-green-100 p-4 rounded-xl">
                  <p className="text-sm text-green-600 font-medium mb-1">시각 집중도</p>
                  <p className="text-3xl font-bold text-green-600">{selectedStudent.face_score}</p>
                </div>
                <div className="bg-gradient-to-br from-purple-50 to-purple-100 p-4 rounded-xl">
                  <p className="text-sm text-purple-600 font-medium mb-1">청각 환경</p>
                  <p className="text-3xl font-bold text-purple-600">{selectedStudent.audio_score}</p>
                </div>
              </div>
              <div className="flex items-center justify-between py-3 border-t border-gray-200">
                <span className="text-sm text-gray-500">마지막 업데이트</span>
                <span className="text-sm font-semibold text-gray-900">{selectedStudent.last_update}</span>
              </div>
            </div>
            <button
              onClick={() => setSelectedStudent(null)}
              className="mt-6 w-full bg-gradient-to-r from-blue-500 to-blue-600 text-white py-3 px-4 rounded-xl font-semibold hover:from-blue-600 hover:to-blue-700 transition-all shadow-lg hover:shadow-xl"
            >
              닫기
            </button>
          </div>
        </div>
      )}
      </div>
    </div>
  );
};

export default TeacherDashboard;
