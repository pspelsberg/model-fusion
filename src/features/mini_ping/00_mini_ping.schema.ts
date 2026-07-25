import * as Joi from 'joi';

export const MiniPingSchema = Joi.object({
  // Example field validation
  id: Joi.string().uuid().required(),
  name: Joi.string().min(3).max(50).required(),
  // Add more fields as necessary, ensuring all inputs are validated
}).unknown(false); // Prevent additional properties
