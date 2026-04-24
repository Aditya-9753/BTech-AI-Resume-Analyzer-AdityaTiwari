import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { bulkRankCandidates } from '../api/aiApi';
import { AlertTriangle } from 'lucide-react';

const BulkRankPage = () => {
  const { token } = useAuth();
  const [jobDescription, setJobDescription] = useState('');
  const [files, setFiles] = useState([]);
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleFilesChange = (event) => {
    setFiles(Array.from(event.target.files).slice(0, 50));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError('');
    setResults(null);

    if (!jobDescription.trim()) {
      setError('Please provide a job description.');
      return;
    }

    if (!files.length) {
      setError('Please upload at least one resume.');
      return;
    }

    setLoading(true);
    try {
      const payload = await bulkRankCandidates({ jobDescription, files, token });
      setResults(payload.data);
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Bulk ranking failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-slate-50 to-cyan-50 py-12 px-4">
      <div className="max-w-6xl mx-auto">
        <div className="mb-10 text-center">
          <h1 className="text-4xl font-bold">📋 Bulk Resume Ranking</h1>
          <p className="text-gray-600 mt-3">
            Upload multiple resumes and rank them against a job description for HR-style candidate selection.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="bg-white rounded-3xl shadow p-8">
            <label className="block mb-3 font-semibold text-gray-800">Job Description</label>
            <textarea
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              rows={6}
              className="w-full rounded-2xl border border-gray-200 p-4 focus:border-blue-500 focus:ring-blue-100"
              placeholder="Paste the job description here..."
            />
          </div>

          <div className="bg-white rounded-3xl shadow p-8">
            <label className="block mb-3 font-semibold text-gray-800">Resume Files</label>
            <input
              type="file"
              multiple
              accept=".pdf,.docx,.doc"
              onChange={handleFilesChange}
              className="block w-full text-sm text-gray-600"
            />
            <p className="text-xs text-gray-500 mt-2">Upload up to 50 resumes, max 25 MB each.</p>
            {files.length > 0 && (
              <div className="mt-4 space-y-2">
                {files.map((file) => (
                  <div key={file.name} className="rounded-xl border border-gray-200 bg-slate-50 p-3 text-sm text-gray-700">
                    {file.name}
                  </div>
                ))}
              </div>
            )}
          </div>

          {error && (
            <div className="rounded-2xl bg-red-50 border border-red-200 p-4 text-sm text-red-700 flex items-center gap-2">
              <AlertTriangle size={18} />
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="inline-flex items-center justify-center rounded-2xl bg-blue-600 px-6 py-3 text-white shadow hover:bg-blue-700 disabled:opacity-60"
          >
            {loading ? 'Ranking candidates...' : 'Rank Resumes'}
          </button>
        </form>

        {results && (
          <div className="mt-10 space-y-6">
            <div className="rounded-3xl bg-white p-8 shadow">
              <h2 className="text-2xl font-semibold mb-4">Ranked Candidates</h2>
              <p className="text-sm text-gray-600 mb-6">Top resumes are sorted by the composite score across semantic fit, keyword overlap, experience, and education.</p>

              <div className="space-y-4">
                {results.ranked_candidates.map((candidate, index) => (
                  <div key={`${candidate.filename}-${index}`} className="rounded-3xl border border-gray-200 p-5">
                    <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                      <div>
                        <p className="text-lg font-semibold">{index + 1}. {candidate.filename}</p>
                        <p className="text-sm text-gray-500">Match: {candidate.overall_score}% • Semantic: {candidate.semantic_score}%</p>
                      </div>
                      <div className="text-right">
                        <p className="text-sm text-gray-600">Skill overlap: {candidate.skill_overlap}%</p>
                        <p className="text-sm text-gray-600">Experience score: {candidate.experience_score}%</p>
                      </div>
                    </div>
                    <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4 text-sm text-gray-700">
                      <div>
                        <p className="font-semibold">Matched Skills</p>
                        <p>{candidate.matched_skills.join(', ') || 'None detected'}</p>
                      </div>
                      <div>
                        <p className="font-semibold">Missing Skills</p>
                        <p>{candidate.missing_skills.join(', ') || 'None detected'}</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default BulkRankPage;
