import React, { useState } from 'react';

const SAMPLE_JOB_DESCRIPTIONS = {
  senior_dev: `Senior Full Stack Developer (React + Node.js)

Requirements:
- 5+ years of experience in web development
- Expert-level knowledge of React, Node.js, and JavaScript
- Strong in database design (MongoDB, PostgreSQL)
- Experience with RESTful APIs and microservices
- Knowledge of Docker and Kubernetes
- Strong OOP and design patterns

Responsibilities:
- Design and develop scalable web applications
- Lead technical architecture decisions
- Mentor junior developers
- Code reviews and quality assurance
- Collaborate with product and design teams

Nice to Have:
- Experience with cloud platforms (AWS, GCP)
- Knowledge of GraphQL
- CI/CD pipeline experience`,

  junior_dev: `Junior Frontend Developer (React)

Requirements:
- 1-2 years of experience in React development
- Strong JavaScript fundamentals
- HTML/CSS proficiency
- Basic understanding of APIs and async programming
- Familiarity with Git

Responsibilities:
- Develop responsive user interfaces
- Fix bugs and improve performance
- Participate in code reviews
- Learn from senior developers
- Contribute to feature development

Nice to Have:
- Experience with Tailwind CSS
- Knowledge of state management (Redux/Context)
- Basic testing experience`,

  devops: `DevOps Engineer / Cloud Infrastructure

Requirements:
- 3+ years of DevOps experience
- Strong knowledge of AWS/Azure/GCP
- Experience with Docker and Kubernetes
- Linux system administration
- CI/CD pipeline tools (Jenkins, GitLab CI)
- Infrastructure as Code (Terraform, CloudFormation)
- Monitoring and logging (ELK, Prometheus)

Responsibilities:
- Design and maintain cloud infrastructure
- Implement CI/CD pipelines
- Monitor system performance
- Security and compliance management
- Automate deployment processes

Nice to Have:
- Terraform expertise
- Kubernetes advanced knowledge
- Python/Bash scripting`
};

const JobDescriptionInput = ({ onJobDescriptionChange }) => {
  const [jobDescription, setJobDescription] = useState('');
  const [selectedTemplate, setSelectedTemplate] = useState('');

  const handleChange = (e) => {
    const value = e.target.value;
    setJobDescription(value);
    onJobDescriptionChange?.(value);
  };

  const loadSampleJD = (templateKey) => {
    const sampleText = SAMPLE_JOB_DESCRIPTIONS[templateKey];
    setJobDescription(sampleText);
    setSelectedTemplate(templateKey);
    onJobDescriptionChange?.(sampleText);
  };

  const handleClear = () => {
    setJobDescription('');
    setSelectedTemplate('');
    onJobDescriptionChange?.('');
  };

  const charCount = jobDescription.length;
  const maxChars = 5000;

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-bold text-gray-800 flex items-center gap-2">
          📋 Job Description (Optional)
        </h3>
        <span className="text-xs text-gray-500">
          {charCount}/{maxChars}
        </span>
      </div>

      {/* Textarea */}
      <div className="relative">
        <textarea
          value={jobDescription}
          onChange={handleChange}
          maxLength={maxChars}
          placeholder="Paste your job description here to improve match scoring..."
          className="w-full h-40 p-4 border-2 border-indigo-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 resize-none font-mono text-sm"
        />
        {charCount > 4000 && (
          <div className="text-right text-xs text-orange-600 mt-1">
            ⚠️ {maxChars - charCount} characters remaining
          </div>
        )}
      </div>

      {/* Info */}
      <div className="flex items-start gap-2 text-sm text-gray-600 bg-indigo-50 p-3 rounded-lg">
        <span className="text-lg">💡</span>
        <div>
          <p className="font-semibold text-gray-700">Tip:</p>
          <p>Adding a job description will make semantic matching more accurate and deliver better suggestions.</p>
        </div>
      </div>

      {/* Template Buttons */}
      <div className="space-y-3">
        <p className="text-sm font-semibold text-gray-700">Sample Templates (Quick Load):</p>
        <div className="grid grid-cols-3 gap-2">
          <button
            type="button"
            onClick={() => loadSampleJD('senior_dev')}
            className={`px-3 py-2 rounded-lg transition-all text-sm font-medium ${
              selectedTemplate === 'senior_dev'
                ? 'bg-indigo-600 text-white shadow-lg'
                : 'bg-indigo-100 text-indigo-700 hover:bg-indigo-200'
            }`}
          >
            👨‍💼 Senior Dev
          </button>
          <button
            type="button"
            onClick={() => loadSampleJD('junior_dev')}
            className={`px-3 py-2 rounded-lg transition-all text-sm font-medium ${
              selectedTemplate === 'junior_dev'
                ? 'bg-green-600 text-white shadow-lg'
                : 'bg-green-100 text-green-700 hover:bg-green-200'
            }`}
          >
            👨‍🎓 Junior Dev
          </button>
          <button
            type="button"
            onClick={() => loadSampleJD('devops')}
            className={`px-3 py-2 rounded-lg transition-all text-sm font-medium ${
              selectedTemplate === 'devops'
                ? 'bg-purple-600 text-white shadow-lg'
                : 'bg-purple-100 text-purple-700 hover:bg-purple-200'
            }`}
          >
            ⚙️ DevOps
          </button>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex gap-2 flex-wrap pt-2 border-t border-gray-200">
        <button
          type="button"
          onClick={handleClear}
          disabled={jobDescription.length === 0}
          className="flex items-center gap-2 px-4 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200 transition-colors text-sm font-medium disabled:opacity-50 disabled:cursor-not-allowed"
        >
          🗑️ Clear All
        </button>
        
        <div className="ml-auto flex gap-2">
          <span className={`px-3 py-2 rounded-lg text-sm font-medium ${
            jobDescription.length > 0
              ? 'bg-green-100 text-green-700'
              : 'bg-gray-100 text-gray-600'
          }`}>
            {jobDescription.length > 0 ? '✅ JD Loaded' : '⭕ No JD'}
          </span>
        </div>
      </div>

      {/* Stats */}
      {jobDescription.length > 0 && (
        <div className="grid grid-cols-2 gap-3 text-xs text-gray-600">
          <div className="bg-blue-50 p-2 rounded">
            <span className="font-semibold">Words:</span> {jobDescription.split(/\s+/).filter(w => w).length}
          </div>
          <div className="bg-blue-50 p-2 rounded">
            <span className="font-semibold">Characters:</span> {charCount}
          </div>
        </div>
      )}
    </div>
  );
};

export default JobDescriptionInput;
