export const handleApiError = (error) => {
  if (error.response) {
    // Server responded with error
    const message = error.response.data?.detail || error.response.data?.message || 'Server error';
    return {
      status: error.response.status,
      message: message,
      isNetworkError: false
    };
  } else if (error.request) {
    // Request made but no response
    return {
      status: null,
      message: 'Network request failed. Please check your connection.',
      isNetworkError: true
    };
  } else {
    // Error in request setup
    return {
      status: null,
      message: error.message || 'An error occurred',
      isNetworkError: false
    };
  }
};

export const getErrorMessage = (error) => {
  const parsed = handleApiError(error);
  return parsed.message;
};

export default handleApiError;
