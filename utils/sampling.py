import numpy as np

def sample_with_temperature(logits, temperature=0.7):
    """
    Applies temperature scaling to raw logits or probability distribution
    and samples a categorical index using Softmax sampling.

    Parameters:
    - logits: Array-like list or numpy array of raw logits or probabilities.
    - temperature: Float (0.1 to 1.0). Lower temperature -> more deterministic;
                   Higher temperature -> more random / varied.

    Returns:
    - Selected integer index.
    """
    temp = max(0.05, float(temperature))
    predictions = np.asarray(logits, dtype=np.float64)
    
    # Take log if values are probabilities to get logits
    if np.all(predictions >= 0) and np.isclose(np.sum(predictions), 1.0, atol=1e-3):
        predictions = np.log(np.maximum(predictions, 1e-10))
        
    scaled_logits = predictions / temp
    
    # Subtract max for numerical stability before exponentiation
    scaled_logits -= np.max(scaled_logits)
    exp_logits = np.exp(scaled_logits)
    probabilities = exp_logits / np.sum(exp_logits)
    
    # Sample from categorical distribution
    return int(np.random.choice(len(probabilities), p=probabilities))
