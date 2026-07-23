export default function FilterBar({ filters, onChange }) {
  const handleChange = (key, value) => {
    onChange({ ...filters, [key]: value });
  };

  return (
    <div className="filter-bar" id="filter-bar">
      <label className="filter-label">
        Sentiment
        <select
          id="filter-sentiment"
          value={filters.sentiment || ''}
          onChange={(e) => handleChange('sentiment', e.target.value)}
        >
          <option value="">All</option>
          <option value="positive">Positive</option>
          <option value="neutral">Neutral</option>
          <option value="negative">Negative</option>
        </select>
      </label>

      <label className="filter-label">
        Severity
        <select
          id="filter-severity"
          value={filters.severity || ''}
          onChange={(e) => handleChange('severity', e.target.value)}
        >
          <option value="">All</option>
          <option value="safe">Safe</option>
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
          <option value="critical">Critical</option>
        </select>
      </label>

      <label className="filter-label">
        Category
        <select
          id="filter-category"
          value={filters.category || ''}
          onChange={(e) => handleChange('category', e.target.value)}
        >
          <option value="">All</option>
          <option value="none">None</option>
          <option value="threat">Threat</option>
          <option value="insult">Insult</option>
          <option value="obscene">Obscene</option>
          <option value="identity_attack">Identity Attack</option>
          <option value="severe_toxicity">Severe Toxicity</option>
        </select>
      </label>

      <label className="filter-label">
        Language
        <select
          id="filter-language"
          value={filters.language || ''}
          onChange={(e) => handleChange('language', e.target.value)}
        >
          <option value="">All</option>
          <option value="english">English</option>
          <option value="hindi">Hindi</option>
          <option value="hinglish">Hinglish</option>
        </select>
      </label>

      <label className="filter-label">
        Username
        <input
          id="filter-username"
          type="text"
          placeholder="Search user..."
          value={filters.username || ''}
          onChange={(e) => handleChange('username', e.target.value)}
        />
      </label>

      <label className="filter-label">
        Search
        <input
          id="filter-keyword"
          type="text"
          placeholder="Keyword..."
          value={filters.q || ''}
          onChange={(e) => handleChange('q', e.target.value)}
        />
      </label>
    </div>
  );
}
