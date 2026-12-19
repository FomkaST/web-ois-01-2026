export default defineEventHandler(event => streamApi(event, `/api/live/events/${idParam(event)}/viewers`))
