import { Request, Response, NextFunction } from 'express';
import { MiniPingService } from './00_mini_ping.service';
import { MiniPingSchema } from './00_mini_ping.schema';

export class MiniPingController {
  private service: MiniPingService;

  constructor(service: MiniPingService) {
    this.service = service;
  }

  async getMiniPing(req: Request, res: Response, next: NextFunction): Promise<void> {
    try {
      // [C-VAL]: Validate input using Joi schema
      const { error, value } = MiniPingSchema.validate(req.body);
      if (error) {
        return res.status(400).json({ error: error.details[0].message });
      }

      const miniPing = await this.service.getMiniPing(value.id);
      res.json(miniPing);
    } catch (error) {
      // [F-EXC]: Handle exceptions gracefully
      next(error);
    }
  }

  async createMiniPing(req: Request, res: Response, next: NextFunction): Promise<void> {
    try {
      // [C-VAL]: Validate input using Joi schema
      const { error, value } = MiniPingSchema.validate(req.body);
      if (error) {
        return res.status(400).json({ error: error.details[0].message });
      }

      const createdMiniPing = await this.service.createMiniPing(value);
      res.status(201).json(createdMiniPing);
    } catch (error) {
      // [F-EXC]: Handle exceptions gracefully
      next(error);
    }
  }
}
