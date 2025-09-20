{
  _id: ObjectId,
  toolId: ObjectId(ref: Tool),
  userId: ObjectId(ref: User),
  startTime: Date,
  endTime: Date,
  duration: Number,
  status: String(success/failed),
  metadata: Object
}